"""
dict_client.py
confiding:utf-8
电子字典客户端
"""
import sys
from socket import *
import getpass
import lock

# 全局变量
ADDR = "127.0.0.1"
PORT = 8888


def send_msg(s, msg):
    """Send a message with error handling for broken connections."""
    try:
        s.send(msg.encode())
        return True
    except OSError as e:
        print(f"发送消息失败: {e}")
        return False


def recv_msg(s):
    """Receive and decode a message with error handling."""
    try:
        data = s.recv(1024)
        if not data:
            print("服务器已断开连接")
            return None
        return data.decode()
    except OSError as e:
        print(f"接收消息失败: {e}")
        return None
    except UnicodeDecodeError as e:
        print(f"消息解码失败: {e}")
        return None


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
    if not send_msg(s, "A " + name + " " + password):
        return
    msg = recv_msg(s)
    if msg is None:
        print("注册失败：无法获取服务器响应")
    elif msg == "OK":
        print("注册成功")
    else:
        print(msg)
        print("注册失败")


def log(s):
    while True:
        name = input("user:")
        password = getpass.getpass()
        if not send_msg(s, "L " + name + " " + password):
            return
        msg = recv_msg(s)
        if msg is None:
            print("登录失败：无法获取服务器响应")
            return
        if msg == "OK":
            print("登陆成功")
            index(s)
            break
        else:
            print("账号或密码错误,请重新输入")
            continue


def index(s):
    while True:
        cmd = input("=======Query=======\n"
                    "1.查单词 2.历史记录 3.注销\n"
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
    if not send_msg(s, "S " + word):
        return
    msg = recv_msg(s)
    if msg is not None:
        print(msg)


def history(s):
    if not send_msg(s, "H"):
        return
    msg = recv_msg(s)
    if msg is not None:
        print(msg)


def main():
    s = socket()
    try:
        s.connect((ADDR, PORT))
    except OSError as e:
        print(f"无法连接到服务器 {ADDR}:{PORT}: {e}")
        sys.exit(1)

    try:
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
                send_msg(s, "Q")
                break
    except KeyboardInterrupt:
        print("\n客户端退出")
    finally:
        try:
            s.close()
        except OSError:
            pass


if __name__ == "__main__":
    main()
