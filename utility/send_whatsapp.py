import requests
import json


baseURL='https://103.229.250.150/'
url = "https://{baseURL}/unified/v2/send"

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
        "id": "15b0cc79c0da45771662021901495",
        "msgtype": 3,
        "type": "image",
        "contenttype": "image/png",
        "mediadata": "https://sample-videos.com/img/Sample-png-image-100kb.png",
        "text": "Thanks for contacting. valuefirst support",
        "addresses": [
        {
            "seq": "6310710c80900d37f7b99f56-20220901",
            "to": " 91XXXXXXXXXX",
            "from": " 91XXXXXXXXXX",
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

response = requests.request("POST", url, headers=headers, data=payload)

print(response.text)