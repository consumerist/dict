"""
dict_server.py
confiding:utf-8
电子字典服务端
模型：多进程 tcp并发
"""
import datetime
import sys
from socket import *
from multiprocessing import *

import lock
from config import ADDR, PORT
from protocol import send_msg, recv_msg, parse_command, RESP_OK
from operation import Database

# 全局变量
db = Database("dict")


def add_account(name, password, config):
    # 返回值True则注册成功
    if db.Search(name, password):
        send_msg(config, RESP_OK)
    else:
        send_msg(config, "用户名已存在")


def log(name, password, config):
    password = lock.lock(password, name)
    result = db.log(name, password)
    if result:
        send_msg(config, RESP_OK)
    else:
        send_msg(config, "账号或密码错误")


def search_word(word, config):
    result = db.Search_word(word)
    if result:
        word_list = " ".join(result)
        word_H = word_list.partition(" ")
        db.Add_History(word_H[0], word_H[2], datetime.datetime.now())
        send_msg(config, word_list)
    else:
        send_msg(config, "该单词不存在")


def History(config):
    ls = db.show_history()
    print(ls)
    result = ""
    for i in ls:
        # 使用元组推导式将元素全部转换为字符类型，再使用join将元组转换为字符串
        word_list = " ".join('%s' % id for id in i)
        result += (word_list + "\n")
    send_msg(config, result)


# 接收客户端请求，分配处理函数
def request(config):
    while True:
        raw = recv_msg(config)
        if not raw:
            config.close()
            break
        cmd_type, args = parse_command(raw)
        if cmd_type == "Q":
            config.close()
            break
        elif cmd_type == "A":
            add_account(args[0], args[1], config)
        elif cmd_type == "L":
            log(args[0], args[1], config)
        elif cmd_type == "S":
            search_word(args[0], config)
        elif cmd_type == "H":
            History(config)


def main():
    s = socket()
    s.setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)
    s.bind((ADDR, PORT))
    s.listen(3)
    print("connect to port %d" % PORT)
    while True:
        try:
            config, addr = s.accept()
            print("come from ", addr)
        except KeyboardInterrupt:
            db.close()
            s.close()
            sys.exit("服务器退出")
        except Exception as e:
            print(e)
            continue
        # 为客户端创建进程
        p = Process(target=request, args=(config,))
        # 父进程结束子进程结束
        p.daemon = True
        p.start()
        p.join()


# 搭建tcp网络模型
if __name__ == "__main__":
    main()
