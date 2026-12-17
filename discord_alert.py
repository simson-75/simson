import requests

WEBHOOK_URL = "           "

message = {
  "content": "트레이딩뷰 무료 알림 테스트입니다.."
}

response = requests.post(WEBHOOK_URL, json=message)

if response.status_cord == 204:
  print("디스코드 알림 전송 성공!")
else:
  print("알림 전송 실패:", response.stayus_code)
