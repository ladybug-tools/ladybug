# coding=utf-8
from ladybug.skymodel import ashrae_revised_clear_sky, \
    estimate_illuminance_from_irradiance, dirint, disc, _get_dirint_coeffs, \
    get_relative_airmass

import pytest
import math


def test_ashrae_revised_clear_sky_2017():
    """Test the 2017 version of the ASHRAE revised clear sky (Tau) model."""
    dir_norm, dif_horiz = ashrae_revised_clear_sky(
        [30, 11], 0.4, 2.3, use_2017_model=True)
    # ab = 1.454 - 0.406 * tb - 0.268 * td + 0.021 * tb * td = 0.69452
    # ad = 0.507 + 0.205 * tb - 0.080 * td - 0.190 * tb * td = 0.23020
    # relative air mass (Kasten and Young 1989) is 1.99429 and 5.11055
    assert dir_norm[0] == pytest.approx(741.615, rel=1e-3)
    assert dir_norm[1] == pytest.approx(408.680, rel=1e-3)
    assert dif_horiz[0] == pytest.approx(95.465, rel=1e-3)
    assert dif_horiz[1] == pytest.approx(49.732, rel=1e-3)


def test_get_relative_airmass_simple():
    """Test that the simple air mass model uses the altitude in degrees."""
    # secant of the zenith angle: 1 / sin(30 deg) = 2 and 1 / sin(90 deg) = 1
    assert get_relative_airmass(30, model='simple') == pytest.approx(2.0)
    assert get_relative_airmass(90, model='simple') == pytest.approx(1.0)


def test_estimate_illuminance_from_irradiance():
    """Test the accuracy of the estimate_illuminance_from_irradiance function."""
    # Test a typical daytime condition
    gh_ill, dn_ill, dh_ill, z_lum = estimate_illuminance_from_irradiance(
        60, 200 + 800 * math.sin(math.radians(60)), 800, 200, 15)
    assert gh_ill == pytest.approx(98882.8147, rel=1e-2)
    assert dn_ill == pytest.approx(79308.3455, rel=1e-2)
    assert dh_ill == pytest.approx(27280.5568, rel=1e-2)
    assert z_lum == pytest.approx(9056.0109, rel=1e-2)

    # test a typical nighttime condition
    gh_ill, dn_ill, dh_ill, z_lum = estimate_illuminance_from_irradiance(
        0, 0, 0, 0, 15)
    assert gh_ill == 0
    assert dn_ill == 0
    assert dh_ill == 0
    assert z_lum == 0


def test_dirint():
    """Test the accuracy of the dirint model against pvlib results."""
    dirint_result = dirint(
        [1038.62, 254.53], [90 - 10.567, 90 - 72.469],
        [175, 175], [93193., 93193.])
    assert dirint_result[0] == pytest.approx(868.8332, rel=1e-2)
    assert dirint_result[1] == pytest.approx(699.65011, rel=1e-2)


def test_dirint_tdew():
    """Test the accuracy of the dirint model against pvlib results."""
    dirint_result = dirint(
        [1038.62, 254.53], [90 - 10.567, 90 - 72.469],
        [175, 175], [93193., 93193.], temp_dew=[10, 10])

    assert dirint_result[0] == pytest.approx(882.1372, rel=1e-2)
    assert dirint_result[1] == pytest.approx(672.5589, rel=1e-2)


def test_dirint_no_delta_kt():
    """Test the accuracy of the dirint model against pvlib results."""
    dirint_result = dirint(
        [1038.62, 254.53], [90 - 10.567, 90 - 72.469], [175, 175],
        [93193., 93193.], use_delta_kt_prime=False)
    assert dirint_result[0] == pytest.approx(861.857, rel=1e-1)
    assert dirint_result[1] == pytest.approx(670.341, rel=1e-3)


def test_dirint_coeffs():
    """Test the dirint coefficients against pvlib results."""
    coeffs = _get_dirint_coeffs()
    assert coeffs[0][0][0][0] == 0.385230
    assert coeffs[0][1][2][1] == 0.229970
    assert coeffs[3][2][6][3] == 1.032260


def test_disc():
    """Test the accuracy of the disc model against pvlib results."""
    disc_result = disc(1000, 80, 1)
    assert disc_result[0] == pytest.approx(611.40543, rel=1e-2)
    assert disc_result[1] == pytest.approx(0.716088, rel=1e-3)
    assert disc_result[2] == pytest.approx(1.014825, rel=1e-3)

    disc_result = disc(200, 20, 150)
    assert disc_result[0] == pytest.approx(203.0609, rel=1e-2)
    assert disc_result[1] == pytest.approx(0.43897, rel=1e-3)
    assert disc_result[2] == pytest.approx(2.89994, rel=1e-3)


def test_disc_overirradiance():
    """Test overirradiance in the disc model."""
    disc_result = disc(3000, 90, 200)

    assert disc_result[0] == pytest.approx(872.544, rel=1e-2)
    assert disc_result[1] == pytest.approx(1.000, rel=1e-3)
    assert disc_result[2] == pytest.approx(0.999493933, rel=1e-3)
