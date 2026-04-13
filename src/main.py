from tkinter import Tk
from gui import PhotoEditingApp

def main():
    root = Tk()
    root.title("Photo Editing Application")
    app = PhotoEditingApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()