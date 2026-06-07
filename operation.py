"""
operation.py
数据库操作模块
思路：
将数据库操作封装成一个类，将dict_server.py需要地数据库功能分别写成方法，在dict_server实例话对象，需要
什么方法直接调用
"""
import logging
import pymysql

logger = logging.getLogger(__name__)


class DatabaseError(Exception):
    """Custom exception for database operation failures."""
    pass


class Database:
    def __init__(self,
                 database=None,
                 host="localhost",
                 port=3306,
                 user="root",
                 password="nsmsmdwyzwy21",
                 charset="utf8"):
        self.cur = None
        self.db = None
        self.host = host
        self.port = port
        self.user = user
        self.password = password
        self.database = database
        self.charset = charset
        self.Connect()

    def Connect(self):
        try:
            self.db = pymysql.connect(host=self.host,
                                      port=self.port,
                                      user=self.user,
                                      password=self.password,
                                      database=self.database,
                                      charset=self.charset)
        except pymysql.Error as e:
            logger.error("Failed to connect to database: %s", e)
            raise DatabaseError(f"Failed to connect to database: {e}") from e

    def Cursor(self):
        if self.db is None:
            raise DatabaseError("Cannot create cursor: no database connection")
        self.cur = self.db.cursor()

    def Search(self, user, pwd):
        sql = "select * from user where name = %s"
        try:
            self.cur.execute(sql, [user, ])
            result = self.cur.fetchone()
        except pymysql.Error as e:
            logger.error("Database error during user lookup: %s", e)
            raise DatabaseError(f"Database error during user lookup: {e}") from e

        if result:
            return False

        try:
            sql = "insert into user (name , password) values (%s,%s)"
            self.cur.execute(sql, [user, pwd])
            self.db.commit()
        except pymysql.Error as e:
            self.db.rollback()
            logger.error("Failed to insert user '%s': %s", user, e)
            raise DatabaseError(f"Failed to register user: {e}") from e
        return True

    def log(self, user, pwd):
        sql = "select * from user where name = %s and password = %s"
        try:
            self.cur.execute(sql, [user, pwd])
            result = self.cur.fetchone()
        except pymysql.Error as e:
            logger.error("Database error during login: %s", e)
            raise DatabaseError(f"Database error during login: {e}") from e
        return bool(result)

    def Search_word(self, word):
        sql = "select * from words where word = %s or interpretation = %s"
        try:
            self.cur.execute(sql, [word, word])
            return self.cur.fetchone()
        except pymysql.Error as e:
            logger.error("Database error during word search: %s", e)
            raise DatabaseError(f"Database error during word search: {e}") from e

    def Add_History(self, word, explain, time):
        sql = "insert into history (word,word_explain,search_time) value (%s,%s,%s)"
        try:
            self.cur.execute(sql, [word, explain, time])
            self.db.commit()
        except pymysql.Error as e:
            self.db.rollback()
            logger.error("Failed to add history entry: %s", e)
            raise DatabaseError(f"Failed to add history entry: {e}") from e

    def show_history(self):
        sql = "select word,word_explain,search_time from history limit 10 "
        try:
            self.cur.execute(sql)
            return self.cur.fetchall()
        except pymysql.Error as e:
            logger.error("Failed to retrieve history: %s", e)
            raise DatabaseError(f"Failed to retrieve history: {e}") from e

    def close(self):
        if self.cur:
            try:
                self.cur.close()
            except pymysql.Error as e:
                logger.warning("Error closing cursor: %s", e)
        if self.db:
            try:
                self.db.close()
            except pymysql.Error as e:
                logger.warning("Error closing database connection: %s", e)
