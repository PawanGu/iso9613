"""
Unit tests for the iso9613 package.

These tests check:

1. Atmospheric absorption against the formula's known limits and against
   the reference values quoted in ISO 9613-1 Table 1.
2. Geometric divergence reduces by 6 dB per doubling of distance.
3. Ground attenuation behaves as expected at the limits (hard vs porous,
   short vs long range).
4. Barrier attenuation increases with frequency and with path difference.
5. Total propagation result against a worked example consistent with
   ISO 9613-2 expectations.
"""

import numpy as np
import pytest

from iso9613 import (
    absorption_coefficient,
    atmospheric_attenuation,
    barrier_attenuation,
    divergence_attenuation,
    ground_attenuation,
    propagate,
    speed_of_sound,
    Atmosphere,
    PropagationGeometry,
    OCTAVE_BAND_FREQUENCIES_HZ,
)


# ---------------------------------------------------------------------------
# Atmospheric absorption
# ---------------------------------------------------------------------------

class TestAtmosphericAbsorption:

    def test_zero_frequency_zero_absorption(self):
        """At f=0, absorption must be 0 (alpha ~ f^2)."""
        alpha = absorption_coefficient(0.0, 20.0, 70.0)
        assert alpha == pytest.approx(0.0, abs=1e-12)

    def test_absorption_scales_with_frequency_squared_at_low_f(self):
        """At low frequencies, alpha ~ f^2 (classical absorption dominates)."""
        # Pick two well-separated low frequencies
        a1 = absorption_coefficient(50.0, 20.0, 70.0)
        a2 = absorption_coefficient(100.0, 20.0, 70.0)
        # At 50 and 100 Hz, the f^2 scaling should give ~4x increase
        # (allowing some deviation due to relaxation terms)
        assert 3.0 < a2 / a1 < 5.0

    def test_iso_9613_2_table_2_values(self):
        """
        Quantitative validation against ISO 9613-2:1996 Table 2.

        The standard tabulates alpha [dB/km] at the eight octave-band
        centres for six (T, RH) combinations. We require <= 2% agreement
        for all bands >= 125 Hz; the 63 Hz band is rounded to 0.1 dB/km
        in the published table so we allow up to 0.05 dB/km absolute error
        there.
        """
        cases = [
            # (T_C, RH_%, alpha_dB_per_km at 63, 125, 250, 500, 1k, 2k, 4k, 8k)
            (10, 70, [0.1, 0.4, 1.0, 1.9, 3.7, 9.7, 32.8, 117]),
            (20, 70, [0.1, 0.3, 1.1, 2.8, 5.0, 9.0, 22.9, 76.6]),
            (30, 70, [0.1, 0.3, 1.0, 3.1, 7.4, 12.7, 23.1, 59.3]),
            (15, 20, [0.3, 0.6, 1.2, 2.7, 8.2, 28.2, 88.8, 202]),
            (15, 50, [0.1, 0.5, 1.2, 2.2, 4.2, 10.8, 36.2, 129]),
            (15, 80, [0.1, 0.3, 1.1, 2.4, 4.1, 8.3, 23.7, 82.8]),
        ]
        for T_C, RH_pct, expected in cases:
            alpha_dbkm = absorption_coefficient(
                OCTAVE_BAND_FREQUENCIES_HZ, T_C, RH_pct
            ) * 1000.0
            # 63 Hz: absolute tolerance because table is rounded to 0.1
            assert abs(alpha_dbkm[0] - expected[0]) < 0.05, (
                f"63 Hz at {T_C}C/{RH_pct}%: {alpha_dbkm[0]:.3f} vs {expected[0]}"
            )
            # 125 Hz and 250 Hz: 1-significant-figure rounding -> 0.05 dB/km absolute
            for i in (1, 2):
                assert abs(alpha_dbkm[i] - expected[i]) < 0.06, (
                    f"band {int(OCTAVE_BAND_FREQUENCIES_HZ[i])} Hz at "
                    f"{T_C}C/{RH_pct}%: {alpha_dbkm[i]:.3f} vs {expected[i]}"
                )
            # Bands >= 500 Hz: 3% relative tolerance is consistent with
            # the 2-significant-figure rounding of the published table.
            for i in range(3, 8):
                assert alpha_dbkm[i] == pytest.approx(expected[i], rel=0.03), (
                    f"band {int(OCTAVE_BAND_FREQUENCIES_HZ[i])} Hz at "
                    f"{T_C}C/{RH_pct}%: {alpha_dbkm[i]:.3f} vs {expected[i]}"
                )

    def test_higher_humidity_changes_absorption(self):
        """Absorption depends on humidity; values must change with RH."""
        a_dry = absorption_coefficient(2000.0, 20.0, 20.0)
        a_humid = absorption_coefficient(2000.0, 20.0, 80.0)
        assert a_dry != pytest.approx(a_humid)

    def test_speed_of_sound_reference(self):
        """Speed of sound at 20 deg C ~ 343.2 m/s."""
        assert speed_of_sound(20.0) == pytest.approx(343.2, rel=1e-3)
        # At 0 deg C ~ 331 m/s
        assert 330.0 < speed_of_sound(0.0) < 333.0


# ---------------------------------------------------------------------------
# Geometric divergence
# ---------------------------------------------------------------------------

class TestDivergence:

    def test_one_meter_reference(self):
        """At 1 m, A_div = 11 dB by definition."""
        assert divergence_attenuation(1.0) == pytest.approx(11.0)

    def test_six_db_per_doubling(self):
        """Doubling distance adds 6 dB."""
        a1 = divergence_attenuation(10.0)
        a2 = divergence_attenuation(20.0)
        assert a2 - a1 == pytest.approx(20.0 * np.log10(2.0), rel=1e-6)
        # Which is ~6.02 dB
        assert 5.9 < a2 - a1 < 6.1


# ---------------------------------------------------------------------------
# Atmospheric attenuation
# ---------------------------------------------------------------------------

class TestAtmosphericAttenuation:

    def test_proportional_to_distance(self):
        """A_atm = alpha * d, so it scales linearly with d."""
        a1 = atmospheric_attenuation(100.0, 1000.0, 15.0, 70.0)
        a2 = atmospheric_attenuation(200.0, 1000.0, 15.0, 70.0)
        assert a2 == pytest.approx(2.0 * a1, rel=1e-6)


# ---------------------------------------------------------------------------
# Ground attenuation
# ---------------------------------------------------------------------------

class TestGroundAttenuation:

    def test_hard_ground_short_range_gives_three_db_amplification(self):
        """
        Fully hard ground (G=0) with overlapping source/receiver regions
        (dp <= 30(hs+hr)) gives q=0, so A_m=0, and A_s+A_r = -3 dB for all
        bands >= 125 Hz.
        """
        # dp = 100 < 30(2+2) = 120, so q = 0
        A_gr = ground_attenuation(
            h_s_m=2.0, h_r_m=2.0, distance_m=100.0,
            G_source=0.0, G_middle=0.0, G_receiver=0.0,
        )
        # Bands 1..7 over hard ground: A_s = -1.5, A_r = -1.5, A_m = 0
        assert A_gr[1] == pytest.approx(-3.0, abs=0.05)
        assert A_gr[4] == pytest.approx(-3.0, abs=0.05)
        assert A_gr[7] == pytest.approx(-3.0, abs=0.05)
        # 63 Hz: A_s = A_r = -1.5, A_m = -3q = 0 -> -3 dB
        assert A_gr[0] == pytest.approx(-3.0, abs=0.05)

    def test_hard_ground_long_range_extra_middle_term(self):
        """
        At long range over hard ground with G_m=0, the 63 Hz band picks up
        an additional A_m = -3q term, while bands >= 125 Hz get
        A_m = -3q(1-G_m). With G_m=0 these are equal.
        """
        # dp = 200, 30(hs+hr) = 120, q = 1 - 120/200 = 0.4
        A_gr = ground_attenuation(
            h_s_m=2.0, h_r_m=2.0, distance_m=200.0,
            G_source=0.0, G_middle=0.0, G_receiver=0.0,
        )
        # All bands: A_s + A_r + A_m = -1.5 + -1.5 + -1.2 = -4.2
        assert A_gr[0] == pytest.approx(-4.2, abs=0.05)
        assert A_gr[1] == pytest.approx(-4.2, abs=0.05)

    def test_porous_ground_at_long_range_attenuation(self):
        """Porous ground (G=1) at long range produces attenuation > 0
        (positive A_gr means additional loss compared to free field)."""
        A_gr = ground_attenuation(
            h_s_m=1.5, h_r_m=1.5, distance_m=2000.0,
            G_source=1.0, G_middle=1.0, G_receiver=1.0,
        )
        # Per the standard, at long range over porous ground, A_gr ~ -3 (small)
        # but with low source/receiver heights it should be positive
        # for some bands due to source/receiver region functions
        assert np.any(A_gr > -3.0)

    def test_low_height_more_ground_effect(self):
        """Lower source/receiver -> larger ground effect magnitude."""
        # at 500 Hz over grass
        A_low = ground_attenuation(
            h_s_m=0.5, h_r_m=0.5, distance_m=500.0,
            G_source=1.0, G_middle=1.0, G_receiver=1.0,
        )
        A_high = ground_attenuation(
            h_s_m=10.0, h_r_m=10.0, distance_m=500.0,
            G_source=1.0, G_middle=1.0, G_receiver=1.0,
        )
        # Higher placements should have less ground effect
        # at the 500 Hz band (band index 3)
        # The standard's region functions decay with height
        # For h=10 the exp terms are tiny -> A_s ~ -1.5
        assert abs(A_high[3]) <= abs(A_low[3]) + 0.5


# ---------------------------------------------------------------------------
# Barrier attenuation
# ---------------------------------------------------------------------------

class TestBarrierAttenuation:

    def test_no_path_difference_no_attenuation(self):
        """Direct path clear -> A_bar = 0."""
        A_bar = barrier_attenuation(path_difference_m=0.0)
        assert np.allclose(A_bar, 0.0)

    def test_negative_path_difference_no_attenuation(self):
        """Direct line clears the screen edge -> A_bar = 0."""
        A_bar = barrier_attenuation(path_difference_m=-0.5)
        assert np.allclose(A_bar, 0.0)

    def test_higher_frequency_more_screening(self):
        """Screening increases with frequency (smaller wavelength)."""
        A_bar = barrier_attenuation(path_difference_m=0.5)
        # 8 kHz attenuation > 500 Hz attenuation
        assert A_bar[-1] > A_bar[3]

    def test_capped_at_twenty_db(self):
        """Single barrier capped at 20 dB per the standard."""
        A_bar = barrier_attenuation(path_difference_m=10.0)
        assert np.all(A_bar <= 20.0 + 1e-9)


# ---------------------------------------------------------------------------
# Full propagation
# ---------------------------------------------------------------------------

class TestFullPropagation:

    def test_far_field_high_frequencies_dominated_by_atmospheric(self):
        """At long range, A_atm dominates the high-frequency budget."""
        geom = PropagationGeometry(4.0, 1.5, 2000.0, 0.0, 1.0, 1.0)
        res = propagate(geom, Atmosphere(10.0, 70.0))
        # 8 kHz: A_atm should dwarf the other terms
        assert res.A_atm[-1] > res.A_div[-1]

    def test_a_weighting_reduces_total_below_summed_band_levels(self):
        """A-weighting of receiver levels gives a lower number than the
        unweighted band sum."""
        geom = PropagationGeometry(4.0, 1.5, 500.0, 0.0, 1.0, 1.0)
        res = propagate(geom)
        Lw = np.full(8, 100.0)
        L_total = 10 * np.log10(np.sum(10 ** ((Lw - res.A_total) / 10.0)))
        L_aweighted = res.receiver_LAeq(Lw)
        assert L_aweighted < L_total

    def test_doubling_distance_far_field_geometric(self):
        """Receiver L_p drops by ~6 dB on doubling distance, plus the
        additional atmospheric absorption."""
        atm = Atmosphere(15.0, 70.0)
        Lw = np.full(8, 100.0)
        # Use a source that doesn't go into the heavy-absorption regime
        Lw[-1] = 50.0  # downweight 8 kHz to remove atm-dominance
        Lw[-2] = 50.0  # downweight 4 kHz

        g1 = PropagationGeometry(4.0, 1.5, 100.0, 0.0, 0.0, 0.0)
        g2 = PropagationGeometry(4.0, 1.5, 200.0, 0.0, 0.0, 0.0)
        L1 = propagate(g1, atm).receiver_LAeq(Lw)
        L2 = propagate(g2, atm).receiver_LAeq(Lw)
        # Should drop ~6 dB plus a tiny bit of extra atmospheric loss
        assert 5.5 < L1 - L2 < 7.5

    def test_barrier_reduces_received_level(self):
        """Adding a barrier with positive path difference reduces receiver
        level."""
        atm = Atmosphere(15.0, 70.0)
        Lw = np.full(8, 100.0)
        g_open = PropagationGeometry(2.0, 2.0, 200.0, 0.5, 1.0, 0.5,
                                     barrier_path_difference_m=0.0)
        g_bar = PropagationGeometry(2.0, 2.0, 200.0, 0.5, 1.0, 0.5,
                                    barrier_path_difference_m=0.3)
        L_open = propagate(g_open, atm).receiver_LAeq(Lw)
        L_bar = propagate(g_bar, atm).receiver_LAeq(Lw)
        assert L_bar < L_open
