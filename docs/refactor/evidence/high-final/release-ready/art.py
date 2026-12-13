"""Ilustraciones vectoriales originales para las simulaciones locales."""


def art(i):
    base = ['#ef9042', '#f9bb74', '#ec8690'][i]
    drawing = [
        """<circle cx="450" cy="420" r="310" fill="#f9d479"/>
        <path fill="#284166" d="M120 310l330 85 330-85v345L450 740l-330-85Z"/>
        <path fill="#fff3cb" d="M142 260q200 0 308 110 108-110 308-110v345q-200 0-308 95-108-95-308-95Z"/>
        <path stroke="#c1693e" stroke-width="13" fill="none" d="M450 370v330M200 372l188 56M200 446l188 56M200 520l188 56M510 428l188-56M510 502l188-56"/>
        <path fill="#d1373d" d="M589 277l55-14v170l-28-19-27 35Z"/>""",
        """<circle cx="580" cy="322" r="142" fill="#ffe4a3"/>
        <path d="M0 455L360 218 537 430 721 307 900 460V900H0" fill="#b54236"/>
        <path d="M0 530L360 218 280 410 460 359 610 565 900 350V900H0" fill="#752e3c"/>
        <path d="M0 575L440 470 700 545 900 480V900H0" fill="#13454e"/>
        <path d="M545 510Q200 530 430 600T180 900H470Q830 680 550 610T545 510" fill="#f6bd69"/>""",
        """<circle cx="450" cy="400" r="310" fill="#facc99"/>
        <g fill="none" stroke="#ae3854" stroke-width="12">
        <path d="M0 520Q450 745 900 505M0 570Q450 795 900 555M0 620Q450 845 900 605M0 670Q450 895 900 655"/></g>
        <g fill="#242339" transform="rotate(-12 450 450)"><path d="M349 521V205L633 165V492H600V264L382 291V521Z"/>
        <ellipse cx="280" cy="538" rx="102" ry="74"/><ellipse cx="539" cy="505" rx="94" ry="74"/></g>"""
    ][i]
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 900"><rect width="900" height="900" fill="{base}"/>{drawing}</svg>'
