"""
operation.py
数据库操作模块
思路：
将数据库操作封装成一个类，将dict_server.py需要地数据库功能分别写成方法，在dict_server实例话对象，需要
什么方法直接调用
"""
import os
import pymysql
import datetime


class Database:
    def __init__(self,
                 database=None,
                 host=None,
                 port=None,
                 user=None,
                 password=None,
                 charset="utf8"):
        self.cur = None
        self.db = None
        self.host = host or os.environ.get("DICT_DB_HOST", "localhost")
        self.port = port or int(os.environ.get("DICT_DB_PORT", "3306"))
        self.user = user or os.environ.get("DICT_DB_USER", "root")
        self.password = password or os.environ.get("DICT_DB_PASSWORD", "")
        self.database = database
        self.charset = charset
        self.Connect()

    def Connect(self):
        self.db = pymysql.connect(host=self.host,
                                  port=self.port,
                                  user=self.user,
                                  password=self.password,
                                  database=self.database,
                                  charset=self.charset)

    def Cursor(self):
        self.cur = self.db.cursor()

    def Search(self, user, pwd):
        sql = "select * from user where name = %s"
        self.cur.execute(sql, [user, ])
        result = self.cur.fetchone()
        if result:
            return False
        else:
            try:
                sql = "insert into user (name , password) values (%s,%s)"
                self.cur.execute(sql, [user, pwd])
                self.db.commit()
            except Exception as e:
                self.db.rollback()
                print(e)
                return False
            else:
                return True

    def get_password(self, user):
        """Retrieve stored password hash for a user."""
        sql = "select password from user where name = %s"
        self.cur.execute(sql, [user])
        result = self.cur.fetchone()
        if result:
            return result[0]
        return None

    def log(self, user, pwd):
        sql = "select * from user where name = %s and password = %s"
        self.cur.execute(sql, [user, pwd])
        result = self.cur.fetchone()
        if result:
            return True
        else:
            return False

    def Search_word(self, word):
        sql = "select * from words where word = %s or interpretation = %s"
        self.cur.execute(sql, [word, word])
        return self.cur.fetchone()

    def Add_History(self, word, explain, time):
        sql = "insert into history (word,word_explain,search_time) value (%s,%s,%s)"
        self.cur.execute(sql, [word, explain, time])
        self.db.commit()
    def show_history(self):
        sql = "select word,word_explain,search_time from history limit 10 "
        self.cur.execute(sql)
        return self.cur.fetchall()
    def close(self):
        self.db.close()
