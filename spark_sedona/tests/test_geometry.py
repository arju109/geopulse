"""Checks the 500 m catchment logic without Spark: project to UTM 43N, buffer, test points."""
from pyproj import Geod, Transformer
from shapely.geometry import Point

STORE = (72.65, 23.22)          # (longitude, latitude)
GEOD = Geod(ellps="WGS84")
TO_UTM = Transformer.from_crs("EPSG:4326", "EPSG:32643", always_xy=True)


def catchment():
    x, y = TO_UTM.transform(*STORE)
    return Point(x, y).buffer(500)


def point_at(distance_m, azimuth):
    lon, lat, _ = GEOD.fwd(STORE[0], STORE[1], azimuth, distance_m)
    return TO_UTM.transform(lon, lat)


def test_point_400m_away_is_inside():
    assert catchment().contains(Point(*point_at(400, 45)))


def test_point_600m_away_is_outside():
    assert not catchment().contains(Point(*point_at(600, 45)))


def test_all_compass_directions_agree_with_distance():
    """Inside/outside decisions must match true distance within 1% in every direction."""
    c = catchment()
    for az in range(0, 360, 30):
        assert c.contains(Point(*point_at(495, az)))
        assert not c.contains(Point(*point_at(505, az)))


def test_swapped_latitude_longitude_is_far_away():
    """The classic bug: (lat, long) instead of (long, lat) puts the point far outside."""
    x, y = TO_UTM.transform(STORE[1], STORE[0])
    assert not catchment().contains(Point(x, y))