import zipfile, io, pypdf
Z=r"D:\poc-dados-data\raw\sprint\infodengue_sprint_24-25.zip"
z=zipfile.ZipFile(Z)
r=pypdf.PdfReader(io.BytesIO(z.read('Data_dictionary_for_sprint.pdf')))
out=[]
for i,p in enumerate(r.pages,1):
    out.append(f"=== DICT p{i} ===\n"+p.extract_text())
open(r"D:\poc-dados-data\revalidacao\cego\dicionario_texto.txt",'w',encoding='utf-8').write("\n".join(out))
r=pypdf.PdfReader(r"C:\Users\raque\OneDrive\Documentos\tcc\pesquisa\objetivos\suplementar-original.pdf")
out=[]
for i,p in enumerate(r.pages,1):
    out.append(f"=== SUPL p{i} ===\n"+p.extract_text())
open(r"D:\poc-dados-data\revalidacao\cego\suplemento_texto.txt",'w',encoding='utf-8').write("\n".join(out))
print(len(r.pages))
