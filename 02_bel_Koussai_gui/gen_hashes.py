"""Generate bcrypt hashes for the seed admin passwords (cost 12).

Run: python gen_hashes.py
"""
import bcrypt

PASSWORDS = ["Admin@123", "Student@123"]


def main():
    for password in PASSWORDS:
        hashed = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt(rounds=12))
        print(f"{password}: {hashed.decode()}")


if __name__ == "__main__":
    main()
