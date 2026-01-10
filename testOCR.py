import easyocr

reader = easyocr.Reader(['en'])  # 'en' pour anglais
result = reader.readtext('Facture.jpg')

for bbox, text, prob in result:
    print(text)
