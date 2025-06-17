import requests

# Base URL
url = "https://cerf.cerfgs.com/cpaas"

# Query Parameters
params = {
    "unicode": "false",
    "from": "CERFGS",
    "to": "919878447129",
    "dltContentId": "1507166245188685280",
    "text": "456123 is the Onetime password (OTP) for your transaction at 789456 for 456123. Do not share this. If not requested, contact Bank Customer Care. CERF."
}

# Headers
headers = {
    "Authorization": "Bearer c5QaKRRL1aMfYKGcrAjxJxQptFvTIOyF",
    "Content-Type": "text/plain"
}


response = requests.post(url, headers=headers, params=params)

print("Status Code:", response.status_code)
print("Response Body:", response.text)
