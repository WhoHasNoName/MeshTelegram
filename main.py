import logging.config
import PIL.Image
import dnevniklib
import telebot
from telebot import types

from time import sleep

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from dnevniklib.utils import Utils
from dnevniklib.homeworks import Homeworks

import base64

import PIL
import io

import telebot.util

'''
import logging
logging.basicConfig(
    level=logging.NOTSET,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler()]
)

logging.debug("Это сообщение уровня DEBUG.")
logging.info("Это сообщение уровня INFO.")
logging.warning("Это сообщение уровня WARNING.")
logging.error("Это сообщение уровня ERROR.")
logging.critical("Это сообщение уровня CRITICAL.")
'''

bot = telebot.TeleBot('7999608906:AAHL2SWXHIIpCLX-70LJzThC6nVdmb-iEW4')
is_captcha = False
is_login_incorrect = False
solution = None
session_tokens = {}

def auth(login, password, message):
    options = Options()
    options.add_argument("headless=new")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--no-sandbox")
    global driver
    driver = webdriver.Chrome(options)
    driver.get("https://school.mos.ru")

    sleep(3)

    driver.find_element(By.CSS_SELECTOR, "div.style_aside-login_action__2KJI4").click()

    sleep(2)

    driver.find_element(By.ID, "login").send_keys(login)
    driver.find_element(By.ID, "password").send_keys(password)
    
    try:
        captcha = driver.find_element(By.CLASS_NAME, "formCaptcha__secret")
        is_captcha = True
    except:
        is_captcha = False
    
    if is_captcha == True:
        url_list = captcha.get_attribute('src')
        header, encoded_link = url_list.split(',', 1)

        image_data = base64.b64decode(encoded_link)

        image = PIL.Image.open(io.BytesIO(image_data))
        image.save('captcha.png')
    
        bot.send_message(message.chat.id, text="Обнаружена капча! Отправляю изображение. Необходимо решить капчу и прислать верный ответ ОДНИМ ЧИСЛОМ. Пример: 100")

        with open("captcha.png", "rb") as captcha_image:
            msg = bot.send_photo(message.chat.id, photo=captcha_image)

        bot.register_next_step_handler(msg, captcha_solver)
    else:
        login_button = driver.find_element(By.ID, "bind").click()
        sleep(5)
        if (login_button == None):
            try:
                global token
                token = driver.get_cookie("aupd_token")['value']
                driver.close()
            except:
                driver.close()
        if token == None:
            msg = bot.send_message(message.chat.id, "Ошибка! Неверный логин или пароль. Повторите попытку.")
            global is_login_incorrect
            is_login_incorrect = True
            input_login(msg)
        else:
            session_tokens[message.chat.id] = token
            token = None
            bot.send_message(message.chat.id, "Вы успешно авторизовались!")
            main_menu(message)

def info(token):
    client = dnevniklib.student.Student(token)

def marks(student, date):
    try:
        get_marks = dnevniklib.marks.Marks(student)
        date_from = Utils.get_normal_date(date[2], date[1], date[0])
        date_to = Utils.get_normal_date(date[5], date[4], date[3])
        marks_response = get_marks.get_marks_by_date(date_from, date_to)
        return marks_response
    except:
        return None

def get_student(token):
    client = dnevniklib.student.Student(token)
    return client

def homework(student, date):
    homework_client = Homeworks(student)
    try:
        date_correct = Utils.get_normal_date(date[2], date[1], date[0])
        homework_response = homework_client.get_homework_by_date(date_correct)
        return homework_response
    except:
        return None
def token_validation(token):
    print("Проверяю действительность токена...")
    try:
        get_student(token)
        print("Токен действителен! Выполняю...")
    except:
        print("Ошибка! Устаревший токен. Обновляю токен...")
        login = input("Введите логин: ")
        password = input("Введите пароль: ")
        auth(login, password)

@bot.message_handler(commands=['start'])

def start(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn1 = types.KeyboardButton("⚙ Авторизация")
    markup.add(btn1)
    bot.send_message(message.chat.id, text="Привет, {0.first_name}! Я - Телеграмм-бот МЭШ, я умею отображать Домашнее Задание, Оценки и многое другое.".format(message.from_user), reply_markup=markup)
@bot.message_handler(content_types=['text'])

def input_login(message):
    if message.text == '⚙ Авторизация' or is_login_incorrect == True:
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        msg = bot.send_message(message.chat.id, 'Введите Логин/Почту и Пароль. ВНИМАНИЕ! Через двоеточие! Пример: login:password', reply_markup=types.ReplyKeyboardRemove())
        bot.register_next_step_handler(msg, getting_credits)

def main_menu(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn1 = types.KeyboardButton("📖 Домашнее задание")
    btn2 = types.KeyboardButton("💯 Оценки")
    btn3 = types.KeyboardButton("🌐 Информация")
    back = types.KeyboardButton("🚪 Выйти")
    markup.add(btn1, btn2, btn3, back)
    msg = bot.send_message(message.chat.id, text="Выберите нужную вам функцию.", reply_markup=markup)
    bot.register_next_step_handler(msg, message_handler)
def message_handler(message):
    if (message.text == "📖 Домашнее задание"):
        after_marks(message)
    elif (message.text == "💯 Оценки"):
        after_input_login(message)
    elif (message.text == "🌐 Информация"):
        client_for(message)
    elif (message.text == "🚪 Выйти"):
        log_out(message)


def getting_credits(message):
    global is_login_incorrect
    #try:
    credit = message.text.split(sep=':')
    global token
    token = None
    bot.send_message(message.chat.id, text="Попытка авторизации...")
    try:
        if len(credit) == 2:
            auth(credit[0], credit[1], message)
            '''
            if token != None:
                bot.send_message(message.chat.id, text="{0.first_name}, вы успешно авторизовались!".format(message.from_user))
                is_login_incorrect = False
                main_menu(message)
            else:
                msg = bot.send_message(message.chat.id, text="Ошибка! Неверный логин или пароль. Повторите попытку.")
                
                is_login_incorrect = True
                input_login(msg)
            '''
        else:
            msg = bot.send_message(message.chat.id, text="Ошибка! Неверный формат ввода логин:пароль. Повторите попытку.")
            is_login_incorrect = True
            input_login(msg)
    except:
        bot.send_message(message.chat.id, text="Упс... Произошла непредвиденная ошибка! Иногда такое случается из-за незначительных сбоев или неверного типа ввода данных. Повторите попытку.")
        is_login_incorrect = True
        input_login(message)

def after_input_login(message):
    msg = bot.send_message(message.chat.id, "С какой и по какую даты взять оценки? (ввод в формате 01-01-2001-02-02-2001)", reply_markup=types.ReplyKeyboardRemove(), parse_mode='Markdown')
    bot.register_next_step_handler(msg, marks_after_input)
def marks_after_input(message):
    marks_date = message.text.split(sep='-')
    marks_output = marks(get_student(session_tokens[message.chat.id]), marks_date)
    if marks_output != None:
        if len(marks_output) > 0:
            for i in range (0, len(marks_output)):
                marks_exits = marks_output[i]
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                mark_output1 = "Предмет: " + str(marks_exits.subject_name)
                mark_output2 = "Оценка: " + str(marks_exits.value)
                mark_output3 = "Коэффициент: " + str(marks_exits.weight)
                mark_output4 =  "Комментарий: " + str(marks_exits.comment)
                bot.send_message(message.chat.id, text=mark_output1)  
                bot.send_message(message.chat.id, text=mark_output2) 
                bot.send_message(message.chat.id, text=mark_output3)
                if (marks_exits.comment):
                    bot.send_message(message.chat.id, text=mark_output4)
        else:
            bot.send_message(message.chat.id, "Нет оценок за выбранную дату.")
        main_menu(message)
    else:
        bot.send_message(message.chat.id, text="Ошибка! Неверно введена дата. Повторите попытку.")
        after_input_login(message)
    
def after_marks(message):
    msg = bot.send_message(message.chat.id, "За какую дату взять домашнее задание? (ввод в формате 01-01-2001)", reply_markup=types.ReplyKeyboardRemove(), parse_mode='Markdown')
    bot.register_next_step_handler(msg, homework_selected)
def homework_selected(message):
    homework_date = message.text.split(sep='-')
    homework_output = homework(get_student(session_tokens[message.chat.id]), homework_date)
    if homework_output != None:
        if len(homework_output) > 0:
            for i in range(0, len(homework_output)):
                homework_out = homework_output[i]
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                homework_output1 = "Предмет: "+ str(homework_out.subject_name)
                homework_output2 = "Дата написания: "+ str(homework_out.created_at)
                homework_output3 = "Описание: "+ str(homework_out.description)
                homework_output4 = "Выполнено: "+ str(homework_out.is_done)
                bot.send_message(message.chat.id, text=homework_output1)  
                bot.send_message(message.chat.id, text=homework_output2) 
                bot.send_message(message.chat.id, text=homework_output3)
        else:
            bot.send_message(message.chat.id, "Нет домашнего задания на выбранную дату.")
        main_menu(message)
    else:
        bot.send_message(message.chat.id, text="Ошибка! Неверно введена дата. Повторите попытку.")
        after_marks(message)

def client_for(message):    
    client2 = get_student(session_tokens[message.chat.id])
    client_output1 = "Имя: " + str(client2.first_name)
    client_output2 = "Фамилия: " + str(client2.last_name)
    client_output3 = "Отчество: " + str(client2.middle_name)
    client_output4 = "Класс: " + str(client2.class_name)
    client_output5 = "Пол: " + str(client2.sex)
    client_output6 = "Возраст: " + str(client2.age)
    client_output7 = "День рождения: " + str(client2.birthdate)
    bot.send_message(message.chat.id, text=client_output1)  
    bot.send_message(message.chat.id, text=client_output2) 
    bot.send_message(message.chat.id, text=client_output3)
    bot.send_message(message.chat.id, text=client_output4)  
    bot.send_message(message.chat.id, text=client_output5) 
    bot.send_message(message.chat.id, text=client_output6)
    bot.send_message(message.chat.id, text=client_output7)
    main_menu(message)

def log_out(message):
    del session_tokens[message.chat.id]
    msg = bot.send_message(message.chat.id, "Вы вышли из аккаунта", reply_markup=types.ReplyKeyboardRemove(), parse_mode='Markdown') 
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn1 = types.KeyboardButton("⚙ Авторизация")
    markup.add(btn1)
    bot.send_message(message.chat.id, text="Привет, {0.first_name}! Я - Телеграмм-бот МЭШ, я умею отображать Домашнее Задание, Оценки и многое другое".format(message.from_user), reply_markup=markup)
    bot.register_next_step_handler(msg, input_login)

@bot.message_handler(content_types=['text'])
def captcha_solver(message):
    global solution
    global is_login_incorrect
    solution = message.text
    driver.find_element(By.NAME, "captcha_answer").send_keys(solution)
    login_button = driver.find_element(By.ID, "bind").click()
    sleep(5)
    if (login_button == None):
        try:
            global token
            token = driver.get_cookie("aupd_token")['value']
            driver.close()
        except:
            driver.close()

    if (token != None):
        session_tokens[message.chat.id] = token
        token = None
        bot.send_message(message.chat.id, "Вы успешно авторизовались!".format(message.from_user))
        main_menu(message)
    else:
        msg = bot.send_message(message.chat.id, "Ошибка! Неверный логин или пароль. Повторите попытку.")
        is_login_incorrect = True
        input_login(msg)


bot.polling(none_stop=True)