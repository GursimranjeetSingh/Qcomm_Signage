import requests
import json
url = f"https://103.229.250.150/unified/v2/send"
authorization='eyJhbGciOiJIUzI1NiJ9.eyJpc3MiOiJJbmZpbml0byIsImlhdCI6MTc1MDE0NzgzMiwic3ViIjoiY2VyZndhaW5mNGM0MDAzMzcyMDNraTk0In0.hDwQMbuJaEU1DAVh6DSmdVi2p_a0-wBGqcRVqJrzvM4'
payload = json.dumps({
"apiver": "1.0",
"whatsapp": {
    "ver": "2.0",
    "dlr": {
    "url": ""
    },
    "messages": [
    {
        "coding": 1,
        "id": "424a483bb860423c1642515478795-61e6cc139a95743a838949f129",
        "msgtype": 1,
        "templateid": 1585370,
        "text": "Alert! A fire has been reported in Block B, 3rd Floor at 2:45 PM. Please evacuate immediately and follow safety protocols. Help is on the way. For assistance, contact 1800-123-4567.",
        "addresses": [
        {
            "seq": "61e6cc139a95743a838949f1-2022011dfg8",
            "to": "919878447129",
            "from": "917428923651",
            "tag": ""
        }
        ]
    }
    ]
}
})
headers = {
'Authorization': '{authorization}',
'Content-Type': 'application/json'
}
print(url)
response = requests.request("POST", url, headers=headers, data=payload)
print(response.text)

