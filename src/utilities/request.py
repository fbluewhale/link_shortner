import requests as main_requests
import json
from datetime import datetime
from typing import Optional, Any, Dict
import logging
import requests as main_requests
from datetime import datetime
from typing import Optional, Any, Dict


def setup_api_logger():
    logger = logging.getLogger("API_Logger")
    logger.setLevel(logging.INFO)
    handler = logging.FileHandler(
        "logs/api_calls.log"
    )  # Logs will be written to 'api_calls.log'
    formatter = logging.Formatter("%(message)s")
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    return logger


api_logger = setup_api_logger()


class Request(object):
    def log(func):
        def decorated_function(self, *args, **kwargs):
            start_time = datetime.now()

            # Assuming context is passed explicitly to each method:
            context = kwargs.pop("context", {})
            if "add_default_headers" in kwargs and kwargs["add_default_headers"]:
                kwargs["headers"] = {
                    **kwargs.get("headers", {}),
                    "User-Id": context.get("user_id", ""),
                    "Username": context.get("username", ""),
                    "Channel": context.get("channel", ""),
                    "Correlation-Id": context.get("correlation_id", ""),
                }

            response = func(self, *args, **kwargs)
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()

            # Log details about the API call
            url = kwargs.get("url")
            api_logger.info(
                json.dumps(
                    {
                        "API Call": func.__name__.upper(),
                        "URL": url,
                        "Duration": duration,
                        "Status": response.status_code,
                        "Response": response.text,
                        "Request": kwargs.get("json") or kwargs.get("data")
                    }
                )
            )

            return response

        return decorated_function

    @log
    def get(
        self, url: str, params: Optional[Dict] = None, **kwargs
    ) -> main_requests.Response:
        response = main_requests.get(url, params=params, **kwargs)
        return response

    @log
    def post(
        self, url: str, data: Any = None, json: Optional[Dict] = None, **kwargs
    ) -> main_requests.Response:
        response = main_requests.post(url, data=data, json=json, **kwargs)
        return response

    @log
    def put(self, url: str, data: Any = None, **kwargs) -> main_requests.Response:
        response = main_requests.put(url, data=data, **kwargs)
        return response

    @log
    def patch(self, url: str, data: Any = None, **kwargs) -> main_requests.Response:
        response = main_requests.patch(url, data=data, **kwargs)
        return response

    @log
    def delete(self, url: str, **kwargs) -> main_requests.Response:
        response = main_requests.delete(url, **kwargs)
        return response

    @log
    def request(self, method: str, url: str, **kwargs) -> main_requests.Response:
        response = main_requests.request(method, url, **kwargs)
        return response


# You can instantiate the Request class in your application scope
requests = Request()
