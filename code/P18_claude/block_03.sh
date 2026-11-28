# Log in and get a token
curl -X POST http://127.0.0.1:5000/login \
  -H "Content-Type: application/json" \
  -d '{"username": "alice", "password": "password123"}'

# Use the token to open the profile
curl http://127.0.0.1:5000/profile \
  -H "Authorization: Bearer <paste-token-here>"
