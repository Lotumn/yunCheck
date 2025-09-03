from genericpath import exists
from re import search
import re
from tabnanny import check
import requests
import os
import urllib.parse
import urllib.request
import time
import pymysql
from datetime import datetime, timedelta
import json
import random

Day = datetime.now().strftime("%Y-%m-%d")#读取开始日期

try:
    #获取授权
    login_url="https://yunzhijia.com/gateway/oauth2/token/getAccessToken"
    T = int(time.time()*1000)
    data = {
        "eid": "",#公司eid
        "secret": "",#签到数据密钥
        "timestamp": T,#时间
        "scope": "resGroupSecret"#级别
        }
    file = requests.post(url=login_url,data=data)#获取授权
    accessToken = file.text
    accessToken = re.search('(?<="accessToken":")\S+?(?=")',accessToken).group()
    #上传数据
    con = pymysql.connect(host='localhost', user='',passwd='',database='', charset='utf8')#连接服务器
    cur = con.cursor()
    ###判断是否为节假日，是的话直接以0/0报错结束
    cur.execute("Select * From `Holiday` where day='%s'"%(Day))
    result = cur.fetchone()
    if (result != None ):
        0/0

    to_url="https://www.yunzhijia.com/gateway/smartatt-core/v2/clockIn/mutiUpload?accessToken=%s"%accessToken

    Check = []
    Names = ['']#打卡人员集合
    for Name in Names:
        cur.execute("Select `openID`,`resignation` From `Personnel` where name = '%s'"%(Name))#根据名字从数据库获取openID和离职日期
        result = cur.fetchone()
        if (result == None ):
            continue
        if (result[0] == None):
            continue
        if (result[0] == ''):
            continue
        if (result[1] != None):
            if (result[1] != ''):
                if (int(time.mktime(result[1]))*1000 < T):#离职日期小于当天则不打卡
                    continue
        openID = result[0]

        headers = {
            'Content-Type':'application/json'
            }

        num1 = random.randint(0, 300)
        #构造打卡信息，建议先获取其他打卡信息后对比构造
        DataOneCheck = {
            "actionType": "IN",#内勤卡
            "clockInTime": (int(time.mktime(time.strptime(Day, "%Y-%m-%d"))) + 30600 - num1) * 1000,#上班卡打卡时间，以08:30往前5分钟内随机漂移
            "openId": openID,
            "positionDetail": "",#打卡地点全称
            "positionName": "",#打卡地点简称
            "rawOffset": 28800000,#时间戳漂移量，北京时间
            "tradeNo": Day + Name + '001'#打卡信息标记，防止重复打卡
            }
        num2 = random.randint(0, 300)
        DataTwoCheck = {
            "actionType": "IN",
            "clockInTime": (int(time.mktime(time.strptime(Day, "%Y-%m-%d"))) + 64800 + num2) * 1000,
            "openId": openID,
            "positionDetail": "",
            "positionName": "",
            "rawOffset": 28800000,
            "tradeNo": Day + Name + '002'
            }
        Check.append(DataOneCheck)
        Check.append(DataTwoCheck)
    data = json.dumps(Check,indent=4)
    print(data)
    file = requests.post(url=to_url,headers=headers,data=data)
    text = file.text
    print(text)
    con.commit()
    cur.close()
    con.close()
    """
    except (AttributeError):
        print("未获取到授权")
    """
except Exception as e:
    # 访问异常的错误编号和详细信息
    print(repr(e))
