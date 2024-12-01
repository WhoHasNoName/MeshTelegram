import dnevniklib
import telebot
from telebot import types

from time import sleep
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from dnevniklib.utils import Utils
from dnevniklib.homeworks import Homeworks
bot = telebot.TeleBot('7999608906:AAHL2SWXHIIpCLX-70LJzThC6nVdmb-iEW4')

is_login_incorrect = False

def auth(login, password):
    options = Options()
    options.add_argument("headless=new")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--no-sandbox")
    driver = webdriver.Chrome(options)
    driver.get("https://school.mos.ru")

    sleep(3)

    driver.find_element(By.CSS_SELECTOR, "div.style_aside-login_action__2KJI4").click()

    sleep(2)

    driver.find_element(By.ID, "login").send_keys(login)
    driver.find_element(By.ID, "password").send_keys(password)
    login_button = driver.find_element(By.ID, "bind").click()
    sleep(3)

    if (login_button == None):
        try:
            auth_token = driver.get_cookie("aupd_token")['value']
        except:
            driver.close()
            return None
            ''' print("Ошибка! Неверный логин или пароль. Повторите попытку.")
            while login_button != None:
                login = input("Введите логин: ")  # нужно будет заменить на ввод по кнопке в телеграм боте
                password = input("Введите пароль: ")  # нужно будет заменить на ввод по кнопке в телеграм боте

                driver.find_element(By.ID, "login").send_keys(login)
                driver.find_element(By.ID, "password").send_keys(password)
                login_button = driver.find_element(By.ID, "bind").click() '''

    driver.close()

    return auth_token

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
    if (message.text == '⚙ Авторизация'):
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        msg = bot.send_message(message.chat.id, 'Введите Логин/Почту и Пароль. ВНИМАНИЕ! Через двоеточие! Пример: login:password', reply_markup=types.ReplyKeyboardRemove())
        credit = msg.text.split(sep=':')
        bot.register_next_step_handler(msg, getting_credits)
    elif is_login_incorrect == True:
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        msg = bot.send_message(message.chat.id, 'Введите Логин/Почту и Пароль. ВНИМАНИЕ! Через двоеточие! Пример: login:password', reply_markup=types.ReplyKeyboardRemove())
        credit = msg.text.split(sep=':')
        #token = bot.register_next_step_handler(msg, auth(credit[0], credit[1]))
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
    try:
        credit = message.text.split(sep=':')
        global token
        bot.send_message(message.chat.id, text="Попытка авторизации...")
        if len(credit) == 2:
            token = auth(credit[0], credit[1])
            if token != None:
                bot.send_message(message.chat.id, text="{0.first_name}, вы успешно авторизовались!".format(message.from_user))
                is_login_incorrect = False
                main_menu(message)
            else:
                msg = bot.send_message(message.chat.id, text="Ошибка! Неверный логин или пароль. Повторите попытку.")
                
                is_login_incorrect = True
                input_login(msg)
        else:
            msg = bot.send_message(message.chat.id, text="Ошибка! Неверный формат ввода логин:пароль. Повторите попытку.")
            is_login_incorrect = True
            input_login(msg)
    except:
        bot.send_message(message.chat.id, text="Пожалуйста, отправляйте только текстовые сообщения!")
        is_login_incorrect = True
        input_login(message)


#def func(message):
#   if (message.text == "Авторизация"):
#       r = telebot.types.ReplyKeyboardRemove()

def after_input_login(message):
    #btn2 = types.KeyboardButton("Оценки")
    msg = bot.send_message(message.chat.id, "С какой и по какую даты взять оценки? (ввод в формате 01-01-2001-02-02-2001)", reply_markup=types.ReplyKeyboardRemove(), parse_mode='Markdown')
    bot.register_next_step_handler(msg, marks_after_input)
def marks_after_input(message):
    marks_date = message.text.split(sep='-')
    marks_output = marks(get_student(token), marks_date)
    if marks_output != None:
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
        main_menu(message)
    else:
        bot.send_message(message.chat.id, text="Ошибка! Неверно введена дата. Повторите попытку.")
        after_input_login(message)
    
def after_marks(message):
    #btn1 = types.KeyboardButton("Домашнее задание")
    msg = bot.send_message(message.chat.id, "За какую дату взять домашнее задание? (ввод в формате 01-01-2001)", reply_markup=types.ReplyKeyboardRemove(), parse_mode='Markdown')
    bot.register_next_step_handler(msg, homework_selected)
def homework_selected(message):
    homework_date = message.text.split(sep='-')
    homework_output = homework(get_student(token), homework_date)
    if homework_output != None:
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
        main_menu(message)
    else:
        bot.send_message(message.chat.id, text="Ошибка! Неверно введена дата. Повторите попытку.")
        after_marks(message)

def client_for(message):
    #btn1 = types.KeyboardButton("Информация")
    client2 = get_student(token)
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
    token = None
    msg = bot.send_message(message.chat.id, "Вы вышли из аккаунта", reply_markup=types.ReplyKeyboardRemove(), parse_mode='Markdown') 
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn1 = types.KeyboardButton("⚙ Авторизация")
    markup.add(btn1)
    bot.send_message(message.chat.id, text="Привет, {0.first_name}! Я - Телеграмм-бот МЭШ, я умею отображать Домашнее Задание, Оценки и многое другое".format(message.from_user), reply_markup=markup)
    bot.register_next_step_handler(msg, input_login)

'''    elif (message.text == "Домашнее задание"):
        msg = bot.send_message(message.chat.id, "С какой и по какую даты взять домашнее задание? (ввод в формате 01-01-2001-02-02-2001) ", reply_markup=types.ReplyKeyboardRemove(), parse_mode='Markdown')
    elif (message.text == "Информация"):
        msg = bot.send_message(message.chat.id, "Вот крч твоя валидка жди сват даун", reply_markup=types.ReplyKeyboardRemove(), parse_mode='Markdown')
    elif (message.text == "Выйти"):
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        button1 = types.KeyboardButton("Авторизация")
        markup.add(button1)
        bot.send_message(message.chat.id, text="Вы вышли из аккаунта", reply_markup=markup)'''

bot.polling(none_stop=True)



#bot.send_message(message.chat.id, text="Пароль")
     #   password = message.text
      #  main(login,password)