"""
dict_server.py
confiding:utf-8
电子字典服务端
模型：多进程 tcp并发
"""
import datetime
import logging
import sys
from socket import *
from multiprocessing import *

import lock
from operation import Database, DatabaseError

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger(__name__)

# 全局变量
ADDR = "127.0.0.1"
PORT = 8888


def init_database():
    """Initialize database connection with proper error handling."""
    try:
        db = Database("dict")
        db.Cursor()
        return db
    except DatabaseError as e:
        logger.critical("Failed to initialize database: %s", e)
        sys.exit(f"无法连接数据库: {e}")


db = init_database()


def add_account(cmd, config):
    if len(cmd) < 3:
        config.send("请求格式错误".encode())
        return
    name = cmd[1]
    password = cmd[2]
    try:
        if db.Search(name, password):
            config.send(b"OK")
        else:
            config.send("用户名已存在".encode())
    except DatabaseError as e:
        logger.error("Registration failed for user '%s': %s", name, e)
        config.send("服务器内部错误，注册失败".encode())


def log(cmd, config):
    if len(cmd) < 3:
        config.send("请求格式错误".encode())
        return
    name = cmd[1]
    password = cmd[2]
    password = lock.lock(password, name)
    try:
        result = db.log(name, password)
        if result:
            config.send(b"OK")
        else:
            config.send("账号或密码错误".encode())
    except DatabaseError as e:
        logger.error("Login failed for user '%s': %s", name, e)
        config.send("服务器内部错误，登录失败".encode())


def search_word(cmd, config):
    if len(cmd) < 2:
        config.send("请求格式错误".encode())
        return
    word = cmd[1]
    try:
        result = db.Search_word(word)
        if result:
            word_list = " ".join(result)
            word_H = word_list.partition(" ")
            try:
                db.Add_History(word_H[0], word_H[2], datetime.datetime.now())
            except DatabaseError as e:
                logger.warning("Failed to record history for '%s': %s", word, e)
            config.send(word_list.encode())
        else:
            config.send("该单词不存在".encode())
    except DatabaseError as e:
        logger.error("Word search failed for '%s': %s", word, e)
        config.send("服务器内部错误，查询失败".encode())


def History(config):
    try:
        ls = db.show_history()
        result = ""
        for i in ls:
            word_list = " ".join('%s' % item for item in i)
            result += (word_list + "\n")
        if not result:
            config.send("暂无历史记录".encode())
        else:
            config.send(result.encode())
    except DatabaseError as e:
        logger.error("Failed to retrieve history: %s", e)
        config.send("服务器内部错误，获取历史记录失败".encode())


def request(config):
    """Handle client requests with proper error handling."""
    try:
        while True:
            try:
                date = config.recv(1024)
            except OSError as e:
                logger.warning("Socket receive error: %s", e)
                break

            if not date:
                break

            try:
                cmd = date.decode().split(" ")
            except UnicodeDecodeError as e:
                logger.warning("Failed to decode client message: %s", e)
                config.send("消息解码失败".encode())
                continue

            if cmd[0] == "Q":
                break
            elif cmd[0] == 'A':
                add_account(cmd, config)
            elif cmd[0] == "L":
                log(cmd, config)
            elif cmd[0] == "S":
                search_word(cmd, config)
            elif cmd[0] == "H":
                History(config)
            else:
                config.send("未知命令".encode())
    except Exception as e:
        logger.error("Unexpected error in client handler: %s", e)
    finally:
        try:
            config.close()
        except OSError:
            pass


def main():
    s = socket()
    s.setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)
    try:
        s.bind((ADDR, PORT))
    except OSError as e:
        logger.critical("Failed to bind to %s:%d: %s", ADDR, PORT, e)
        sys.exit(f"无法绑定端口: {e}")
    s.listen(3)
    logger.info("Server listening on %s:%d", ADDR, PORT)

    while True:
        try:
            config, addr = s.accept()
            logger.info("Connection from %s", addr)
        except KeyboardInterrupt:
            logger.info("Server shutting down")
            db.close()
            s.close()
            sys.exit(0)
        except OSError as e:
            logger.error("Error accepting connection: %s", e)
            continue

        p = Process(target=request, args=(config,))
        p.daemon = True
        p.start()


# 搭建tcp网络模型
if __name__ == "__main__":
    main()
