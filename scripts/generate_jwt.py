from src.core.security import create_access_token
import sys

if __name__ == "__main__":
	if len(sys.argv) < 2:
		print("Usage: python scripts/generate_jwt.py <user_id> [role]")
		sys.exit(1)
	user_id = sys.argv[1]
	role = sys.argv[2] if len(sys.argv) > 2 else "user"
	token = create_access_token(user_id, role)
	print(token)
