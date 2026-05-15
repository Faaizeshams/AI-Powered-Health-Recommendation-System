import os, zipfile
src = r'c:\Users\Priyanshu New\OneDrive\Desktop\Project Final'
dst = r'c:\Users\Priyanshu New\OneDrive\Desktop\Project_Final.zip'
x = {'node_modules', '.next', 'venv', '__pycache__', '.git', '.idea', '.vscode'}
with zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED) as z:
    for r, d, f in os.walk(src):
        d[:] = [i for i in d if i not in x]
        for file in f:
            z.write(os.path.join(r, file), os.path.relpath(os.path.join(r, file), src))
print('Success! Zip created at Desktop.')
