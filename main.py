import panel as pn
from statistic_front.WebWindow import PanelInterface

if __name__ == '__main__':
    interface = PanelInterface()
    pn.serve(interface.view(), port=5006, show=True, autoreload=True)
