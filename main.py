import os

os.chdir(os.path.dirname(os.path.abspath(__file__)))

from gui import CVAnalizUygulamasi

if __name__ == "__main__":
    uygulama = CVAnalizUygulamasi()
    uygulama.mainloop()
