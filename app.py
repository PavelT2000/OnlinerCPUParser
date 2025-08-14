import sqlite3
import requests
import json
from bs4 import BeautifulSoup
import os


def updateDB():
    tech_data={}
    onliner_data={}
    conn=sqlite3.connect('myDataBase.db')
    cursor=conn.cursor()
    cursor.execute("CREATE TABLE if NOT EXISTS Proccessors(" \
    "producer text,"\
    "model Text," \
    "price Real," \
    "rating Real," \
    "power Real," \
    "use float" \
    ")")
    cursor.execute("DROP TABLE Proccessors")
    cursor.execute("CREATE TABLE if NOT EXISTS Proccessors(" \
    "producer text,"
    "model Text," \
    "price Real," \
    "rating Real," \
    "power Real," \
    "use float" \
    ")")
    for i in range(1,20):
        os.system('cls')
        print(f"{i}/19 technical city")
        request=requests.get(f'https://technical.city/ru/cpu/rating?&pg={i}')
        soup=BeautifulSoup(request.text,'html.parser')
        table=soup.find('tbody',id="rating_table_data")
        rows=table.find_all("tr")
        for row in rows:
            cells=row.find_all("td")
            if len(cells)==7:
                name=cells[1].text.strip()
                rating = cells[3].text.strip()
                power = cells[6].text.strip().split()[0]
                power=power if power!='−' else -1
                tech_data[name.lower()]={
                    "rating":float(rating),
                    "power":float(power)
                }

    # file=open('text.txt','w',encoding='utf-8')
    # file.write(request.content.decode('utf-8'))
    # file.close()
    
    for i in range(1,32):
        os.system('cls')
        print(f"{i}/31 onliner")
        request=requests.get(f'https://catalog.onliner.by/cpu?page={i}')
        soup=BeautifulSoup(request.content,'html.parser')
        script_tag = soup.find('script', type='application/ld+json')
        data = json.loads(script_tag.string)
        items = data.get('itemListElement', [])
        for item in items:
            name=item.get('item').get('name')
            producer=name.split()[0]
            model=' '.join(name.split()[1:])

            price=item.get('item').get('offers').get('price')
            onliner_data[model.lower()]={
            "producer":str(producer),
            "price":float(price if price else 0)
            }   
    combined=[] 
    for name in onliner_data:

        if name.split()[-1]=='(box)' or name.split()[-1]=='(wof)':
            prettyName=' '.join(name.split()[:-1])
        else:
            prettyName=name
        if prettyName in tech_data:
            entry={
                "producer":onliner_data[name]['producer'],
                "model":name,
                "price":onliner_data[name]['price'],
                "rating":tech_data[prettyName]['rating'],
                "power":tech_data[prettyName]["power"]   
            }
            combined.append(entry)

        
    for proc in combined:
        if proc['price']!=0:
            cursor.execute("""
            INSERT INTO Proccessors (producer, model, price, rating, power,use) VALUES(?, ?, ?, ?, ?, ?)
            """,(proc['producer'], proc['model'],proc['price'],proc['rating'],proc['power'], proc['rating']/proc['price']
            ))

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

