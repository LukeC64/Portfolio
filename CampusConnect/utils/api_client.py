import requests


class APIClient:
    """A client for making HTTP requests to external APIs used by CampusConnect.

    This class provides a reusable interface for sending GET and POST requests
    to external data sources (such as campus event APIs or third-party services).
    It handles base URL configuration, optional API key authentication via request
    headers, and returns parsed JSON responses.

    Attributes:
        base_url (str): The root URL of the API endpoint (e.g., "https://api.example.com").
        api_key (str or None): An optional API key sent as a Bearer token in the
            Authorization header. Defaults to None if no key is required.
        headers (dict): A dictionary of HTTP headers included with every request.
            Automatically populated with the Authorization header when an api_key
            is provided.
    """

    def __init__(self, base_url, api_key=None):
        """Initialize the APIClient with a base URL and an optional API key.

        Sets up the base URL and constructs the default headers for all requests.
        If an api_key is provided, it is added to the Authorization header as a
        Bearer token so every request is authenticated automatically.

        Args:
            base_url (str): The root URL of the API to connect to.
            api_key (str, optional): An API key used for authentication. If provided,
                it is included in the Authorization header of every request.
                Defaults to None.
        """
        self.base_url = base_url
        self.api_key = api_key
        self.headers = {}
        if self.api_key:
            self.headers["Authorization"] = f"Bearer {self.api_key}"

    def get(self, endpoint, params=None):
        """Send a GET request to the specified API endpoint and return JSON data.

        Constructs the full URL by joining the base_url with the given endpoint,
        then sends a GET request with any optional query parameters. Returns the
        response body parsed as a Python dictionary or list.

        Args:
            endpoint (str): The path to append to the base URL
                (e.g., "/events" produces "https://api.example.com/events").
            params (dict, optional): A dictionary of query string parameters to
                include in the request (e.g., {"category": "music", "limit": 10}).
                Defaults to None.

        Returns:
            dict or list: The JSON response from the API parsed into a Python object.

        Raises:
            requests.exceptions.HTTPError: If the server returns a 4xx or 5xx status code.
            requests.exceptions.ConnectionError: If a network connection problem occurs.
            requests.exceptions.Timeout: If the request times out.
        """
        url = f"{self.base_url}{endpoint}"
        response = requests.get(url, headers=self.headers, params=params)
        response.raise_for_status()
        return response.json()

    def post(self, endpoint, data=None):
        """Send a POST request to the specified API endpoint with a JSON body.

        Constructs the full URL by joining the base_url with the given endpoint,
        then sends a POST request with the provided data serialized as JSON.
        Useful for submitting new records or triggering server-side actions.

        Args:
            endpoint (str): The path to append to the base URL
                (e.g., "/register" produces "https://api.example.com/register").
            data (dict, optional): A dictionary of data to send as the JSON request body.
                Defaults to None.

        Returns:
            dict: The JSON response from the API parsed into a Python dictionary,
                typically confirming the result of the POST operation.

        Raises:
            requests.exceptions.HTTPError: If the server returns a 4xx or 5xx status code.
            requests.exceptions.ConnectionError: If a network connection problem occurs.
            requests.exceptions.Timeout: If the request times out.
        """
        url = f"{self.base_url}{endpoint}"
        response = requests.post(url, headers=self.headers, json=data)
        response.raise_for_status()
        return response.json()
