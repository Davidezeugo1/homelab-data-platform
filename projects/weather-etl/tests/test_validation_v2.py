import json
import pytest
from unittest.mock import Mock, patch

from run_weather_V2 import extract_weather, validate_weather, store_weather


def test_extract_weather():

    # 1. Create fake weather data
    fake_data = {
        "latitude": 38.952625,
        "longitude": -92.36982,
        "current": {
            "time": "2026-11-19T10:00",
            "temperature_2m": 56
        }
    }

    # 2. Create a fake S3 client
    mock_s3 = Mock()

    # 3. Replace the real dependencies
    with patch(
        "run_weather_V2.create_s3_client",
        return_value=mock_s3
    ) as mock_create_s3:

        with patch(
            "run_weather_V2.fetch_weather",
            return_value=fake_data
        ) as mock_fetch_weather:

            # 4. Run the function
            raw_object_key = extract_weather()

    # 5. Check the returned object key
    assert raw_object_key == (
        "weather/38.952625_-92.36982/20261119_1000.json"
    )

    # 6. Check that the S3 client was created
    mock_create_s3.assert_called_once()

    # 7. Check that weather data was fetched
    mock_fetch_weather.assert_called_once()

    # 8. Check that data was uploaded
    mock_s3.put_object.assert_called_once()

    uploaded_data = mock_s3.put_object.call_args.kwargs

    assert uploaded_data["Bucket"] == "raw-data"
    assert uploaded_data["Key"] == raw_object_key
    assert json.loads(uploaded_data["Body"]) == fake_data

def test_extract_weather_api_failure():
    mock_s3 = Mock()
    
    with patch(
        "run_weather_V2.create_s3_client",
        return_value = mock_s3
    ) as mock_create_s3:
        with patch (
            "run_weather_V2.fetch_weather",
            side_effect = RuntimeError("API unavailable")
        )as mock_weather :
            with pytest.raises(RuntimeError, match = "API"):
                extract_weather()

        # Verify the expected behavior
    mock_create_s3.assert_called_once()
    mock_weather.assert_called_once()
    mock_s3.put_object.assert_not_called()


def test_s3_put_object():
    fake_data= {
        "latitude": 38.952625,
        "longitude": -92.36982,
        "current": {
            "time": "2026-11-19T10:00",
            "temperature_2m": 56
        }
    }
    mock_s3 = Mock()
    mock_s3.put_object.side_effect = Exception("Failed to upload raw weather data to MinIO")

    with patch(
        "run_weather_V2.create_s3_client",
        return_value = mock_s3
    ) as created_mock_s3:
        with patch (
            "run_weather_V2.fetch_weather",
            return_value = fake_data
        ) as mock_fetch:
                
            with pytest.raises(Exception, match = "Failed to upload raw weather data to MinIO" ):
                extract_weather()
    
    mock_s3.put_object.put_object.assert_not_called()

def test_validate_weather():
    fake_data = {
        "latitude" : 38.952625,
        "longitude" : -92.36982,
        "current" : {
            "time" : "2026-11-19T10:00",
            "temperature_2m" : 56
        }
    }
    mock_body = Mock()
    mock_body.read.return_value = json.dumps(fake_data).encode("utf-8")
    mock_s3 = Mock()
    mock_s3.get_object.return_value = {"Body": mock_body}
    fake_raw_object = "weather/38.952625_-92.36982/20261119_1000.json" 

    with patch(
        "run_weather_V2.create_s3_client", 
        return_value = mock_s3
    ) as mock_s3_client:
        with patch (
            "run_weather_V2.weather_validation",
            return_value = (56, "success") 
        ) as mock_weather_validation:
        
            result = validate_weather(fake_raw_object)

    
    mock_s3_client.assert_called_once()
    mock_weather_validation.assert_called_once_with(fake_data)
    mock_s3.get_object.assert_called_once_with(
        Bucket="raw-data",
        Key=fake_raw_object
    )
    assert result["latitude"] == fake_data["latitude"]
    assert result["longitude"] == fake_data["longitude"]
    assert result["time"] == fake_data["current"]["time"]
    assert result["temperature"] == 56
    assert result["message"] == "success"


def test_validation_minio_failure():
    mock_s3 = Mock()
    mock_s3.get_object.side_effect = Exception("Failed to download raw data from MinIO")
    fake_raw_object = "weather/38.952625_-92.36982/20261119_1000.json" 

    with patch (
        "run_weather_V2.create_s3_client", return_value = mock_s3
    ) as mock_s3_client:
        with patch (
            "run_weather_V2.weather_validation",
            return_value = (56, "success") 
        ) as mock_weather_validation:
            with pytest.raises(Exception, match= "Failed to download raw data from MinIO"):
                validate_weather(fake_raw_object)

    #mock_s3.assert_not_called()
    mock_s3.get_object.assert_called_once_with(
        Bucket="raw-data",
        Key=fake_raw_object
    )
    mock_weather_validation.assert_not_called()

def test_Json_decoder_failure():
    mock_body = Mock()
    mock_body.read.return_value = b"not valid JSON"

    mock_s3 = Mock()
    invalid_json = {"Body" : mock_body}
    mock_s3.get_object.return_value = invalid_json

    fake_raw_object = "weather/38.952625_-92.36982/20261119_1000.json"

    with patch (
        "run_weather_V2.create_s3_client",
        return_value = mock_s3
    ) as mock_s3_create:
        with patch (
            "run_weather_V2.weather_validation",
            return_value = ("temperature", "message")
        ) as mock_valiated_weather:
            with pytest.raises(json.JSONDecodeError):
                validate_weather(fake_raw_object)

    mock_s3_create.assert_called_once()
    mock_valiated_weather.assert_not_called()
    mock_s3.get_object.assert_called_once_with(
        Bucket="raw-data",
        Key=fake_raw_object
    )


def test_Unicodedecode_failure():
    mock_body = Mock()
    mock_body.read.return_value = b"\xff\xfe\xfa"

    mock_s3 = Mock()
    invalid_json = {"Body" : mock_body}
    mock_s3.get_object.return_value = invalid_json

    fake_raw_object = "weather/38.952625_-92.36982/20261119_1000.json"

    with patch (
        "run_weather_V2.create_s3_client",
        return_value = mock_s3
    ) as mock_s3_create:
        with patch (
            "run_weather_V2.weather_validation",
            return_value = ("temperature", "message")
        ) as mock_valiated_weather:
            with pytest.raises(UnicodeDecodeError):
                validate_weather(fake_raw_object)

    mock_s3_create.assert_called_once()
    mock_valiated_weather.assert_not_called()
    mock_s3.get_object.assert_called_once_with(
        Bucket="raw-data",
        Key=fake_raw_object
    )

def test_reject_weather():
    fake_data= {
        "latitude": 38.952625,
        "longitude": -92.36982,
        "current": {
            "time": "2026-11-19T10:00",
            "temperature_2m": 500
        }
    }
    mock_body = Mock()
    mock_body.read.return_value = json.dumps(fake_data).encode("utf-8")
    mock_s3 = Mock()
    mock_s3.get_object.return_value = {"Body": mock_body}

    fake_raw_object = "weather/38.952625_-92.36982/20261119_1000.json"

    with patch(
        "run_weather_V2.create_s3_client",
        return_value = mock_s3 
    ) as mock_s3_create:
        with patch (
            "run_weather_V2.weather_validation",
            return_value = (None, "Temperature outside acceptable range")
        ) as mock_validated_weather:
            with pytest.raises(ValueError, match = "Temperature" ):
                validate_weather(fake_raw_object)

    mock_s3.get_object.assert_called_once_with(
    Bucket="raw-data",
    Key=fake_raw_object
    )

    mock_validated_weather.assert_called_once_with(fake_data)


def test_store_weather():
    fake_validated_weather={
        "latitude": 38.952625,
        "longitude": -92.36982,
        "time": "2026-11-19T10:00",
        "temperature": 19,
        "units": "℃",
        "message": "Success"
    }
    fake_raw_object = "weather/38.952625_-92.36982/20261119_1000.json"

    mock_s3 = Mock()

    with patch (
        "run_weather_V2.create_s3_client",
        return_value = mock_s3
    ) as mock_s3_create:
        
        result = store_weather (fake_validated_weather, fake_raw_object)
    
    mock_s3.put_object.assert_called_once()

    uploaded_data = mock_s3.put_object.call_args.kwargs

    assert uploaded_data["Bucket"] == "validated-data"
    assert json.loads(uploaded_data["Body"]) == fake_validated_weather
    assert uploaded_data["ContentType"] == "application/json"
    assert result == fake_raw_object
    mock_s3_create.assert_called_once()

def test_serialization_failure():
    
    fake_validated_weather={
        "latitude": 38.952625,
        "longitude": -92.36982,
        "time": "2026-11-19T10:00",
        "temperature": 19,
        "units": "℃",
        "message": "Success",
        "invalid_field": {1, 2, 3}
    }
    fake_raw_object = "weather/38.952625_-92.36982/20261119_1000.json"
    
    mock_s3 = Mock()

    with patch (
        "run_weather_V2.create_s3_client",
        return_value = mock_s3
    ) as mock_s3_client:
        with pytest.raises(TypeError, match = "not JSON serializable"):
            store_weather(fake_validated_weather, fake_raw_object)

    mock_s3.put_object.assert_not_called()



def test_minio_upload_failure():

    fake_validated_weather={
        "latitude": 38.952625,
        "longitude": -92.36982,
        "time": "2026-11-19T10:00",
        "temperature": 19,
        "units": "℃",
        "message": "Success"
    }
    fake_raw_object = "weather/38.952625_-92.36982/20261119_1000.json"
    mock_s3 = Mock()
    mock_s3.put_object.side_effect = RuntimeError(
        "Failed to upload validated weather data to MinIO"
    )

    with patch (
        "run_weather_V2.create_s3_client",
        return_value = mock_s3
    ) as mock_s3_client:
        with pytest.raises(RuntimeError, match = "Failed to upload"):
            store_weather(fake_validated_weather, fake_raw_object)     



    mock_s3.put_object.assert_called_once()
    

