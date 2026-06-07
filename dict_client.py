"""
dict_client.py
confiding:utf-8
电子字典客户端
"""
from socket import *
import getpass

import lock
from config import ADDR, PORT
from protocol import send_msg, recv_msg, build_command, RESP_OK


def add_account(s):
    while True:
        name = input("User:")
        if not name:
            print("账号不能为空")
            continue
        break
    while True:
        password = getpass.getpass()
        if not password:
            print("密码不能为空")
            continue
        password1 = getpass.getpass("Again:")
        if password1 != password:
            print("两次密码不一样")
            continue
        break
    password = lock.lock(password, name)
    send_msg(s, build_command("A", name, password))
    msg = recv_msg(s)
    if msg == RESP_OK:
        print("注册成功")
    else:
        print(msg)
        print("注册失败")


def log(s):
    while True:
        name = input("user:")
        password = getpass.getpass()
        send_msg(s, build_command("L", name, password))
        resp = recv_msg(s)
        if resp == RESP_OK:
            print("登陆成功")
            index(s)
            break
        else:
            print("账号或密码错误,请重新输入")
            continue


def index(s):
    while True:
        cmd = input("=======Query=======\n"
                    "1.查单词 2.历史记录 3注销\n"
                    "===================\n"
                    "请输入操作命令:")
        if cmd == "1":
            search_word(s)
        elif cmd == "2":
            history(s)
        elif cmd == "3":
            break


def search_word(s):
    word = input("请输入查询单词/翻译:")
    send_msg(s, build_command("S", word))
    print(recv_msg(s))


def history(s):
    send_msg(s, build_command("H"))
    print(recv_msg(s))


def main():
    # 搭建tcp网络模型
    s = socket()
    s.connect((ADDR, PORT))
    while True:
        cmd = input("-------Welcome------\n"
                    "  1.注册 2.登录 3.退出\n"
                    "--------------------\n"
                    "请输入操作：")
        if cmd == "1":
            add_account(s)
        elif cmd == '2':
            log(s)
        elif cmd == '3':
            send_msg(s, build_command("Q"))
            s.close()
            break


if __name__ == "__main__":
    main()
