import csv
import re
import pandas as pd
import os
import matplotlib.pyplot as plt
import cowsay
from fpdf import FPDF
from datetime import datetime
#import pyttsx3


class PDF(FPDF):
    def header(self):
        # Setting font: helvetica bold 15
        self.set_font("helvetica", style="B", size=15)
        # Moving cursor to the right:
        self.cell(80)
        # Performing a line break:
        self.ln(20)

    def footer(self):
        # Position cursor at 1.5 cm from bottom:
        self.set_y(-15)
        # Setting font: helvetica italic 8
        self.set_font("helvetica", style="I", size=8)
        # Printing page number:
        self.cell(0, 10, f"Page {self.page_no()}/{{nb}}", align="C")


def main():
    #try:
    salario = input("Ingrese su ultimo salario mensual: ")
    salario=int(salario)
    #if sys.argv[1]=="-w":
    facturas = []
    i = int(input("Cuantos productos desea registrar?: "))
    for i in range(i):
        print(f"Producto {i+1}")

        nombre = input("Ingrese el nombre del producto: ")
        precio = input("Ingrese el precio del producto: ")
        fecha = time(input("Ingrese la fecha de compra: ").replace(" ", ""))
        facturas.append({"Nombre": nombre ,"Precio": int(precio),"Fecha": fecha})
    Factura(facturas)
    print("Factura generada.")
    with open("factura.csv", "r") as file:
        reader = csv.DictReader(file)
        for row in reader:
            print(f"""\n-------------------------------------------------------------------------
                {row['Nombre']}\nPrecio: {row['Precio']}\nFecha: {row['Fecha']}""")
        total = sum(int(factura["Precio"]) for factura in facturas)
        print(f"""\n-------------------------------------------------------------------------
              El total de las compras es: ${total}\n-------------------------------------------------------------------------""")
    total=int(total)

    ahorrado, porcentaje = Calculo(salario, total)
    fechaActual = datetime.now().strftime("%d/%m/%Y")
    datos(ahorrado, porcentaje, total, salario, fechaActual)
    if salario > total:
        says= f"""
              Usted para este registro a gastado el {porcentaje:.2f}%\n de su salario y a ahorrado ${ahorrado} pesos.
              """
        #engine = pyttsx3.init()
        cowsay.cow(says)
        #engine.say(says)
        #engine.runAndWait()

    elif salario < total:
        says= f"""
              Usted para este registro a gastado el {porcentaje:.2f}%\n de su salario y a sobre pasado ${ahorrado} pesos.
              """
        #engine = pyttsx3.init()
        cowsay.cow(says)
        #engine.say(says)
        #engine.runAndWait()

    #except IndexError:
        #print("No se proporcionó ninguna opción. Use -w para escribir o -r para leer. la factura")
    guardar()
    pdf = PDF()
    pdf.add_page()
    pdf.image("cuadro_factura_plt.png", w=pdf.epw, y=150)
    pdf.image("cuadro_datos_plt.png", w=pdf.epw, y=60)
    pdf.add_page()
    pdf.image("grafico_porcentaje.png", w=pdf.epw, y=60)
    pdf.output("Reporte.pdf")

def Factura(facturas):
    with open("factura.csv", "w") as file:
        writer = csv.DictWriter(file, fieldnames=["Nombre", "Precio", "Fecha"])
        writer.writeheader()
        for factura in facturas:
            writer.writerow(factura)
    return facturas

def Calculo(salario, total):
    ahorrado = int(salario) - int(total)
    porcentaje = (int(total) / int(salario)) * 100
    return ahorrado, porcentaje

def time(date):
    if re.match(r"^(0[1-9]|[12][0-9]|3[01])/(0[1-9]|1[0-2])/(200\d|20[1-9]\d)$", date):
        return date
    elif not re.match(r"^(200\d|20[1-9]\d)-(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])$", date):
        raise ValueError("Fecha no válida")
    else:
        raise ValueError("Fecha no válida. Use el formato DD/MM/YYYY.")

def datos(ahorrado, porcentaje, total, salario, fechaActual):
    if os.path.exists("datos.csv"):
        with open("datos.csv", "r") as file:
            reader = csv.reader(file)
            rows = list(reader)
            data_rows = rows[1:]
            num_rows = len(data_rows)

        with open("datos.csv", "a") as file:
            writer = csv.DictWriter(file, fieldnames=["Num_Registro","Ahorrado", "Porcentaje", "Total", "Salario", "Fecha_Registrada"])
            writer.writerow({"Num_Registro": f"{num_rows+1}", "Ahorrado": ahorrado, "Porcentaje": f"{porcentaje:.2f}", "Total": total, "Salario": salario, "Fecha_Registrada": fechaActual})
    else:
        with open("datos.csv", "w") as file:
            writer = csv.DictWriter(file, fieldnames=["Num_Registro","Ahorrado", "Porcentaje", "Total", "Salario", "Fecha_Registrada"])
            writer.writeheader()
        with open("datos.csv", "w") as file:
            writer = csv.DictWriter(file, fieldnames=["Num_Registro","Ahorrado", "Porcentaje", "Total", "Salario", "Fecha_Registrada"])
            writer.writerow({"Num_Registro":1, "Ahorrado": ahorrado, "Porcentaje": f"{porcentaje:.2f}", "Total": total, "Salario": salario, "Fecha_Registrada": fechaActual})

def guardar():
    with open('datos.csv', 'r') as f:
        reader = csv.reader(f)
        cabecera = next(reader)

    with open('datos.csv', 'r') as d:
        reader2 = csv.DictReader(d)
        datos = list(reader2)

    dato=[]

    for fila in datos:
        dato.append((int(fila['Num_Registro']), int(fila['Ahorrado']), fila['Porcentaje'], int(fila['Total']), int(fila['Salario']), fila['Fecha_Registrada']))


    fig, ax = plt.subplots(figsize=(10, 4))
    ax.axis('off')
    tabla = ax.table(cellText=dato, colLabels=cabecera, loc='center', cellLoc='center')
    tabla.auto_set_font_size(False)
    tabla.set_fontsize(10)
    plt.title('Datos Registrados', fontsize=14, fontweight='bold')
    plt.savefig('cuadro_datos_plt.png', bbox_inches='tight', dpi=300)

    with open('factura.csv', 'r') as fa:
        lector = csv.reader(fa)
        cabFactura = next(lector)

    with open('factura.csv', 'r') as F:
        lector2 = csv.DictReader(F)
        datosFactura = list(lector2)

    factura=[]

    for filas in datosFactura:
        factura.append((filas['Nombre'], filas['Precio'], filas['Fecha']))

    fig, ax = plt.subplots(figsize=(18, 4))
    ax.axis('off')
    tabla = ax.table(cellText=factura, colLabels=cabFactura, loc='center', cellLoc='center')
    tabla.auto_set_font_size(False)
    tabla.set_fontsize(10)
    plt.title('Factura', fontsize=14, fontweight='bold')
    plt.savefig('cuadro_factura_plt.png', bbox_inches='tight', dpi=300)

    dt = pd.read_csv('datos.csv')
    fig, ax = plt.subplots()
    X2=[str(dt['Salario'][i]) for i in range(len(dt))]
    Y2 = dt['Porcentaje']
    plt.bar(X2, Y2, color='red')
    plt.ylim(0 , 100)
    plt.xlabel('Salario mensual (en millones de pesos, simplificado en dos digitos)')
    plt.ylabel('Porcentaje de gasto respecto al salario (%)')
    plt.title('Relación entre Salario y Porcentaje')
    plt.savefig('grafico_porcentaje.png', bbox_inches='tight', dpi=300)

if __name__ == "__main__":
    main()

