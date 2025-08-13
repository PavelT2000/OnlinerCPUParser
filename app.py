import sqlite3
import requests
import json
from bs4 import BeautifulSoup
import os

def updateDB():
    conn=sqlite3.connect('myDataBase.db')
    cursor=conn.cursor()
    cursor.execute("CREATE TABLE if NOT EXISTS Proccessors(" \
    "name Text," \
    "price Real" \
    ")")
    cursor.execute("DROP TABLE Proccessors")
    
    
    for i in range(1,32):
        os.system('cls')
        print(f"{i}/31")
        request=requests.get(f'https://catalog.onliner.by/cpu?page={i}')
        soup=BeautifulSoup(request.content,'html.parser')
        script_tag = soup.find('script', type='application/ld+json')
        data = json.loads(script_tag.string)
        items = data.get('itemListElement', [])
        for item in items:
            name=item.get('item').get('name')
            price=item.get('item').get('offers').get('price')
            cursor.execute(f"INSERT INTO Proccessors (name, price) VALUES ('{name}', {price if price else 0});")
    print('Таблица обновлена')        
    conn.commit()
    conn.close()

updateDB()
conn=sqlite3.connect('myDataBase.db')
cursor=conn.cursor()
cursor.execute('SELECT * FROM Proccessors WHERE price<>0')
procs=cursor.fetchall()
sum=0
for item in procs:
    sum+=item[1]

print(f'Кол-во процессоров на данный момент:{len(procs)}')
print(f'Цена всех процессоров на данный момент:{format(sum,'.2f')} белорусских рублей')
print(f'Средняя цена процессора:{format((sum/len(procs)),'.2f')} белорусских рублей')
# cursor.execute('DROP TABLE users2;')

