import dnevniklib
from dnevniklib.utils import Utils
from dnevniklib.homeworks import Homeworks

from time import sleep

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

def auth(login, password):
    options = Options()
    #options.add_argument("headless=new")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--no-sandbox")
    service = Service(executable_path="D:\Alex\PyCharm\Projects\MeshBot\chromedriver-win64\chromedriver.exe")
    driver = webdriver.Chrome(service=service, options=options)
    driver.get("https://school.mos.ru")

    sleep(3)

    driver.find_element(By.CSS_SELECTOR, "div.style_aside-login_action__2KJI4").click()

    sleep(2)

    driver.find_element(By.ID, "login").send_keys(login)
    driver.find_element(By.ID, "password").send_keys(password)
    login_button = driver.find_element(By.ID, "bind").click()

    if (login_button == None):
        auth_token = driver.get_cookie("aupd_token")['value']
    else:
        print("Ошибка! Неверный логин или пароль. Повторите попытку.")
        while login_button != None:
            login = input("Введите логин: ")  # нужно будет заменить на ввод по кнопке в телеграм боте
            password = input("Введите пароль: ")  # нужно будет заменить на ввод по кнопке в телеграм боте

            driver.find_element(By.ID, "login").send_keys(login)
            driver.find_element(By.ID, "password").send_keys(password)
            login_button = driver.find_element(By.ID, "bind").click()

    driver.close()

    return auth_token

def info(token):
    client = dnevniklib.student.Student(token)
    print("Имя:", client.first_name)    #заменяются на вывод в телеграм боте
    print("Фамилия:", client.last_name)
    print("Отчество: ", client.middle_name)
    print("Класс: ", client.class_name)
    print("Пол: ", client.sex)
    print("Возраст: ", client.age)
    print("День рождения: ", client.birthdate)

def marks(student):
    get_marks = dnevniklib.marks.Marks(student)
    date = input("С какой и по какую даты взять оценки? (ввод в формате 01-01-2001-02-02-2001) ", ).split(sep="-")    #нужно будет заменить на ввод в тг боте по кнопке
    date_from = Utils.get_normal_date(date[2], date[1], date[0])
    date_to = Utils.get_normal_date(date[5], date[4], date[3])
    marks_response = get_marks.get_marks_by_date(date_from, date_to)
    for i in range (0, len(marks_response)):
        marks_output = marks_response[i]
        print("Предмет:", marks_output.subject_name)    # нужно будет заменить на вывод в тг боте по кнопке
        print("Оценка:", marks_output.value)
        print("Коэффициент:", marks_output.weight)
        if (marks_output.comment):
            print("Комментарий:", marks_output.comment)

def get_student(token):
    client = dnevniklib.student.Student(token)
    return client

def homework(student):
    homework_client = Homeworks(student)
    date_input = input("С какой и по какую даты взять домашнее задание? (ввод в формате 01-01-2001-02-02-2001) ", ).split(sep="-")  # нужно будет заменить на ввод в тг боте по кнопке
    date_correct = Utils.get_normal_date(date_input[2], date_input[1], date_input[0])
    homework_response = homework_client.get_homework_by_date(date_correct)
    for i in range(0, len(homework_response)):
        homework_output = homework_response[i]
        print("Предмет:", homework_output.subject_name)
        print("Дата написания:", homework_output.created_at)
        print("Описание:", homework_output.description)
        print("Выполнено:", homework_output.is_done)

def token_validation(token):
    print("Проверяю действительность токена...")
    try:
        get_student(token)
        print("Токен действителен! Выполняю...")
    except:
        print("Ошибка! Устаревший токен. Обновляю токен...")
        login = input("Введите логин: ")
        password = input("Введите пароль: ")
        client_token = auth(login, password)
        return client_token

def main():
    login = input("Введите логин: ")    #нужно будет заменить на ввод в тг боте по кнопке
    password = input("Введите пароль: ")    #нужно будет заменить на ввод в тг боте по кнопке
    command = input("Введите команду: ")    #нужно будет заменить на ввод в тг боте по кнопке
    auth_token = auth(login, password)
    while command != "Оценки" and command != "Информация" and command != "Домашнее Задание":
        print("Ошибка! Команда не распознана. Повторите попытку.")
        command = input("Введите команду: ")  # нужно будет заменить на ввод в тг боте по кнопке
    if command == "Оценки":
        token_validation(auth_token)
        marks(get_student(auth_token))
    elif command == "Информация":
        token_validation(auth_token)
        info(auth_token)
    elif command == "Домашнее Задание":
        token_validation(auth_token)
        homework(get_student(auth_token))

if __name__ == "__main__":
    main()