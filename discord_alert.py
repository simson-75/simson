import requests

WEBHOOK_URL = "https://discord.com/api/webhooks/1583029934597873827/rOX6wUtx-o_Nt2dNEvJnf-d3BUyDeiAM7LKRDH12vQkk3Mv6c-ZnEXD37-pF845EPEk6"

message = {
  "content": "트레이딩뷰 무료 알림 테스트입니다.."
}

response = requests.post(WEBHOOK_URL, json=message)

if response.status_cord == 204:
  print("디스코드 알림 전송 성공!")
else:
  print("알림 전송 실패:", response.stayus_code)
