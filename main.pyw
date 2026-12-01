from PIL import Image, ImageTk
from PIL.ImageEnhance import Brightness
import tkinter as tk
from tkinter.ttk import Progressbar, Style
from tkinter.filedialog import asksaveasfilename
from tkinter.font import families
from random import random as ran, choice
from os import listdir, mkdir, remove
from os.path import isdir
from subprocess import Popen
from zipfile import ZipFile
from json import load
# Fetch sprites

if not isdir("./assets"):
    mkdir("./assets")
characters = listdir("./assets")
vis = tk.Tk()

errortext = tk.StringVar()
for c in characters:
    if not isdir("./assets/"+c):
        ext = c.split(".")[-1]
        if ext == "zip":
            zip = ZipFile("./assets/" + c, 'r')
            zip.extractall("./assets/")
            zip.close()
            remove("./assets/" + c)
        else:
            characters.remove(c)
            errortext.set("Unexpected file in assets folder: " + c)

characters = listdir("./assets/")

vis.attributes("-fullscreen", 1)
vis.title("Super cool wallpaper visualizer")

rows = min(len(characters)+1, 16)
columns = (len(characters)+1) / 16
if columns % 1 != 0:
    columns = int(columns) + 1
else:
    columns = int(columns)

root = tk.Tk()
root.geometry(f"{columns*300+50}x{60 + min(16, len(characters)+1)*60}")
root.title("Deltarune Wallpaper Maker")
root.attributes("-topmost", 1)
root.bind("")
root.config(bg="#000")

wid = root.winfo_screenwidth()
hei = root.winfo_screenheight()
img = Image.new("RGBA", (wid, hei), "#000F")
previmgs = []
tkimg = ImageTk.PhotoImage(img)
imgdisplay = tk.Label(vis, image=tkimg)
imgdisplay.place(relwidth=1, relheight=1)

chances:dict[str, tk.IntVar] = {}
scales:dict[str, tk.Scale] = {}
entries:dict[str, tk.Entry] = {}

for i in [
    "Determination Mono Web",
    "Fixedsys",
    "MS Serif",
    "Terminal"
]:
    if i in families():
        font = i
        break

style = {
    "font":(font, 13),
    "background":"#000",
    "foreground":"#FFF",
    "relief":tk.FLAT,
    "border":2,
}
scalestyle = {
    "activebackground":"#000",
    "sliderlength":15,
    "troughcolor":"#000",
    "highlightthickness":0
}
btnstyle = {
    "activebackground":"#000",
    "activeforeground":"#FFF"
}

for c in range(len(characters)):
    chances[characters[c]] = tk.IntVar(root, 0)
    scales[characters[c]] = tk.Scale(
        root,
        from_=0,
        to=10000,
        width=8,
        variable=chances[characters[c]],
        orient="horizontal",
        showvalue=False,
        label=characters[c].capitalize(),
        **style,
        **scalestyle
        )
    scales[characters[c]].place(
        width=-110,
        relwidth=1/columns,
        relx = (c//16)/columns,
        x=80,
        y=70+(c%16)*42
        )
    entries[characters[c]] = tk.Entry(
        root,
        textvariable=chances[characters[c]],
        insertbackground="#FF0",
        highlightthickness=2,
        highlightcolor="#FFF",
        justify=tk.RIGHT,
        **style
        )
    entries[characters[c]].place(
        width = 60,
        
        x = 20,
        relx = (c//16)/columns,
        y=80+(c%16)*42
    )

addimgbtn = tk.Button(
    root,
    text="* Open image folder...",
    **style
    )
addimgbtn.place(width=-20, relwidth=1/columns, x=20, y=70+(len(characters)%16)*42, relx=(len(characters)//16)/columns)

def openfolder(event):
    root.attributes("-topmost", 0)
    addimgbtn.config(text="Restart program to update", state="normal", fg="#F00")
    Popen("explorer .\\assets")

def onenterbtn(event:tk.Event):
    event.widget.config(fg="#FF0", activeforeground="#FF0")
def onenterscale(event:tk.Event):
    event.widget.config(fg="#FF0")
def onleavebtn(event:tk.Event):
    event.widget.config(fg="#FFF", activeforeground="#FFF")
def onleavescale(event:tk.Event):
    event.widget.config(fg="#FFF")
addimgbtn.bind("<Button-1>", openfolder)
root.bind_class("Button", "<Enter>", onenterbtn)
root.bind_class("Button", "<Leave>", onleavebtn)
root.bind_class("Scale", "<Enter>", onenterscale)
root.bind_class("Scale", "<Leave>", onleavescale)
root.bind_class("Entry", "<Enter>", onenterscale)
root.bind_class("Entry", "<Leave>", onleavescale)
vis.bind_class("Scale", "<Enter>", onenterscale)
vis.bind_class("Scale", "<Leave>", onleavescale)
vis.bind_class("Button", "<Enter>", onenterbtn)
vis.bind_class("Button", "<Leave>", onleavebtn)
spritescale = tk.IntVar(root, 1+int(ran()*10))
spritescalescale = tk.Scale(
    root,
    from_= 1,
    to= 10,
    variable= spritescale,
    orient= "horizontal",
    label= "Scale",
    **style,
    **scalestyle
    )
spritescalescale.place(width=-200, relwidth=1, x=80)
darkness = tk.Variable(vis, 0)
darkerror = False
def setdarkness(*args):
    global img, tkimg, darkerror
    aux = Brightness(img).enhance(1-float(darkness.get()))
    tkimg = ImageTk.PhotoImage(aux)
    imgdisplay.config(image=tkimg)
    if darkness.get() == "1.00":
        errortext.set("Darkness set to 1. Image is black.")
        darkerror = True
    elif darkerror:
        errortext.set("")
        darkerror = False
    #vis.update()
darknessbar = tk.Scale(
    vis,
    from_=0,
    to= 1,
    resolution=0.01,
    label="Darkness",
    showvalue=True,
    variable = darkness,
    command = setdarkness,
    orient= "horizontal",
    **style,
    **scalestyle
)
darknessbar.place(x=0, rely=1, anchor=tk.SW, relwidth=1)
countinglabel = tk.Label(
    vis,
    text="",
    fg="#FF0",
    bg="#000",
    highlightthickness=3,
    highlightcolor="#FFF",
    font=("Determination Mono Web", 17),
    justify="center")
countinglabel.place(width=150, x=0, y=-100, height=40)
pbar = Progressbar(vis, style="success.Striped.Horizontal.TProgressbar")
pbar.place(y=-100, relwidth=1, x=0, height=15)

errorlabel = tk.Label(
    vis,
    font=(font, 13),
    background="#000",
    foreground="#F00",
    textvariable=errortext
    )
errorlabel.place(x=0, y=-40, relx=1, rely=1, anchor=tk.SE)

cancelbtn = tk.Button(
    vis,
    text="* Cancel",
    **style,
    **btnstyle
)

cancelbtn.place(y=-100, height=30, width=80, x=150)
def cancelgeneration(event):
    global running
    running = False
cancelbtn.bind("<Button-1>", cancelgeneration)

running = False

def generate(event):
    global characters, chances, spritescale, tkimg, wid, hei, imgdisplay, img, countinglabel, pbar, root, running, errortext, previmgs
    #root.geometry(f"{columns*300+50}x0")
    chancelist = []
    scale = spritescale.get()
    for c in characters:
        chancelist += [c]*chances[c].get()
    spramount = len(chancelist)
    if spramount == 0:
        errortext.set("No characters were selected")
        return None
    countinglabel.place(y=15)
    cancelbtn.place(y=15)
    generatebtn.config(fg="#888")
    generatebtn.unbind("<Button-1>")
    root.iconify()
    previmgs += [img.copy()]
    undobtn.bind("<Enter>", onenterbtn)
    undobtn.bind("<Leave>", onleavebtn)
    undobtn.config(
        foreground="#FFF",
        activeforeground="#FFF"
    )
    if len(previmgs) > 15:
        previmgs.pop(0)
    pbar.config(maximum=spramount, value=0)
    pbar.place(y=0)
    running = True
    for i in range(spramount):
        if not running:
            break
        char = chancelist.pop(int(ran()*len(chancelist)))
        try:
            aux = Image.open("./assets/" + char + "/" + choice(listdir("./assets/" + char)))
        except Exception as e:
            errortext.set(str(e))
            continue
        aux = aux.resize((aux.size[0]*scale, aux.size[1]*scale), Image.Resampling.NEAREST)
        img.alpha_composite(aux, ((int(ran()*(wid+aux.size[0]))-aux.size[0])//scale*scale, (int(ran()*(hei+aux.size[1]))-aux.size[1])//scale*scale))
        if i % 10 == 0:
            countinglabel.config(text=str(i) + "/" + str(spramount))
            pbar.config(value=i)
            root.update()
            if i % 200 == 0:
                tkimg = ImageTk.PhotoImage(img)
                imgdisplay.config(image=tkimg)
                vis.update()
    
    setdarkness()
    countinglabel.place(y=-100)
    cancelbtn.place(y=-100)
    pbar.place(y=-100)
    root.deiconify()
    #root.geometry(f"{columns*300+50}x{60 + min(16, len(characters)+1)*50}")
    generatebtn.config(fg="#FFF")
    generatebtn.bind("<Button-1>", generate)


def save(event):
    global img, root, errorlabel
    root.attributes("-topmost", 0)
    darkimg = Brightness(img).enhance(1-float(darkness.get()))
    fp = asksaveasfilename(title="Save new background", initialfile="background.png", defaultextension=".png")
    if fp == "":
        return None
    try:
        darkimg.save(fp)
    except ValueError:
        errorlabel.config(text="Error! Unknown image file extension '." + fp.split(".")[-1] + "'")
    root.attributes("-topmost", 1)

generatebtn = tk.Button(
    root,
    text="* Generate",
    justify=tk.LEFT,
    anchor=tk.W,
    **style,
    **btnstyle
    )
generatebtn.bind("<Button-1>", generate)
generatebtn.place(x=-115, y=5, width=110, relx=1, height=20)

savebtn = tk.Button(
    root,
    text="* Save...",
    justify=tk.LEFT,
    anchor=tk.W,
    **style,
    **btnstyle
    )
savebtn.bind("<Button-1>", save)
savebtn.place(x=-115,y=25, width=110, relx=1, height=20)

def reset(event):
    global img, wid, hei, tkimg, previmgs
    previmgs += [img.copy()]
    undobtn.config(
        foreground="#FFF",
        activeforeground="#FFF"
    )
    if len(previmgs) > 15:
        previmgs.pop(0)
    img = Image.new("RGBA", (wid, hei), "#000")
    tkimg = ImageTk.PhotoImage(img)
    imgdisplay.config(image=tkimg)
    vis.update()

resetbtn = tk.Button(
    root,
    text= "* Reset",
    justify=tk.LEFT,
    anchor=tk.W,
    **style,
    **btnstyle
    )
resetbtn.bind("<Button-1>", reset)
resetbtn.place(x=-115, y=45, width=110, relx=1, height=20)

def undo(event):
    global previmgs, img
    if len(previmgs) == 0:
        errortext.set("No history")
        return None
    img = previmgs.pop()
    setdarkness()

undobtn = tk.Button(
    root,
    text= "* Undo",
    justify=tk.LEFT,
    anchor=tk.W,
    **style,
    **btnstyle
)
undobtn.place(x=-115, y=65, width=110, relx=1, height=20)
undobtn.bind("<Button-1>", undo)
def quit(event):
    root.quit()

root.bind("<Destroy>", quit)

root.mainloop()
try:
    vis.destroy()
except tk.TclError:
    pass
except Exception as e:
    print(e)