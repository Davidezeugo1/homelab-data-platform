import pytest
from run_weather_V2 import build_weather_object_key


valid_data = {
    "latitude": 38.952625,
    "longitude": -92.36982,
    "current": {
        "time": "2026-11-18T15:15"
    }
}


def test_valid_object_key():
    result = build_weather_object_key(valid_data)

    assert result == (
        "weather/38.952625_-92.36982/20261118_1515.json"
    )


def test_missing_current():
    data = valid_data.copy()
    data.pop("current")

    with pytest.raises(ValueError, match="current"):
        build_weather_object_key(data)


def test_missing_time():
    data = {
        **valid_data,
        "current": {}
    }

    with pytest.raises(ValueError, match="time"):
        build_weather_object_key(data)


def test_invalid_latitude():
    data = {
        **valid_data,
        "latitude": "not-a-number"
    }

    with pytest.raises(ValueError, match="latitude"):
        build_weather_object_key(data)


def test_invalid_longitude():
    data = {
        **valid_data,
        "longitude": 200
    }

    with pytest.raises(ValueError, match="Longitude"):
        build_weather_object_key(data)

def test_missing_latitude():
    data = {
        **valid_data,
        "latitude" : None 
    }

    with pytest.raises(ValueError, match= "latitude"):
        build_weather_object_key(data)

def test_missing_longitude():
    data = {
        **valid_data,
        "longitude" : None 
    }

    with pytest.raises(ValueError, match= "longitude"):
        build_weather_object_key(data)

def test_invalid_timestamp():
    data = {
        **valid_data,
        "current":{
        "time" : "yesterday"
        } 
    }

    with pytest.raises(ValueError, match= "timestamp"):
        build_weather_object_key(data)

def test_empty_timestamp():
    data = {
        **valid_data,
        "current":{
            "time" : ""
        } 
    }
    with pytest.raises(ValueError, match= "time"):
        build_weather_object_key(data)

def test_invalid_current_type():
    data = {
        **valid_data,
        "current": "bad date" 
    }
    with pytest.raises(ValueError, match= "current"):
        build_weather_object_key(data)

def test_invalid_coordinate():
    data = {
        **valid_data,
        "longitude" : float("nan")
    } 
    
    with pytest.raises(ValueError, match= "longitude"):
        build_weather_object_key(data)


@pytest.mark.parametrize(
    "field, value, expected_message",
    [
        ("latitude", -91, "Latitude"),
        ("latitude", 91, "Latitude"),
        ("longitude", -181, "Longitude"),
        ("longitude", 181, "Longitude"),
    ]
)
def test_coordinate_out_of_range( field, value, expected_message):
    data = {
        **valid_data,
        field : value
    } 
    
    with pytest.raises(ValueError, match = expected_message):
        build_weather_object_key(data)  

@pytest.mark.parametrize(
    "field, value, expected_message",
    [
        ("latitude", -90, "Latitude"),
        ("latitude", 90, "Latitude"),
        ("longitude", -180, "Longitude"),
        ("longitude", 180, "Longitude"),
    ]
)
def test_coordinate_boundary_values( field, value, expected_message):
    data = {
        **valid_data,
        field : value
    } 
    result= build_weather_object_key(data)
    assert isinstance(result, str)
    assert result.startswith("weather/")