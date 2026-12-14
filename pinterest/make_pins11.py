"""Pins 44, 48, 53, 54, 55 (Dec 23 to Jan 1 batch). Shelf and guide pins with fresh angles.
Run: python3 make_pins11.py OUTDIR FONTDIR  (FONTDIR holds Fraunces.ttf and Nunito.ttf from google/fonts)
"""
import sys, os
from PIL import Image, ImageDraw, ImageFont

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
FD = sys.argv[2] if len(sys.argv) > 2 else "/tmp/fonts"
W, H = 1000, 1500

CREAM = "#f8f5ef"; INK = "#3b3631"; MUTED = "#6f675e"; RED = "#b9765a"; RED_D = "#9a5e45"
SAGE = "#9aab8a"; SAGE_SOFT = "#e6ebdf"; WOOD = "#d9c3a5"; BLUE = "#9db3bf"; BLUE_SOFT = "#e3eaee"
TEAL = "#4f7f7a"; WHITE = "#ffffff"; PINK = "#f6e4e1"


def serif(size, wght=800):
    f = ImageFont.truetype(os.path.join(FD, "Fraunces.ttf"), size)
    f.set_variation_by_axes([min(144, size), wght, 0, 0])
    return f


def sans(size, wght=700):
    f = ImageFont.truetype(os.path.join(FD, "Nunito.ttf"), size)
    f.set_variation_by_axes([wght])
    return f


def wrap(d, text, font, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw:
            cur = t
        else:
            lines.append(cur); cur = w
    lines.append(cur)
    return lines


def block(d, text, font, fill, x, y, maxw, gap=1.18, center=False, cx=None):
    lh = int(font.size * gap)
    for ln in wrap(d, text, font, maxw):
        if center:
            d.text((cx - d.textlength(ln, font=font) / 2, y), ln, font=font, fill=fill)
        else:
            d.text((x, y), ln, font=font, fill=fill)
        y += lh
    return y


def pill(d, text, cy, bg, fg, font):
    tw = d.textlength(text, font=font)
    x0 = W / 2 - tw / 2 - 30
    d.rounded_rectangle([x0, cy - 30, W - x0, cy + 30], radius=30, fill=bg)
    d.text((W / 2, cy), text, font=font, fill=fg, anchor="mm")


def footer(d, bg=INK, fg=WHITE):
    d.rectangle([0, 1390, W, H], fill=bg)
    d.text((W / 2, 1445), "littlelearningshelf.com", font=sans(38, 800), fill=fg, anchor="mm")


NAVY = "#2f4858"; SNOW = "#eef3f6"


def check_mark(d, x, y, col=WHITE):
    d.line([x, y + 10, x + 9, y + 20], fill=col, width=6)
    d.line([x + 9, y + 20, x + 25, y], fill=col, width=6)


# Pin 44: snow day and nature read alouds (ticket stubs)
def pin44():
    im = Image.new("RGB", (W, H), NAVY); d = ImageDraw.Draw(im)
    import random
    random.seed(4)
    for _ in range(70):
        x, y, r = random.randint(0, W), random.randint(0, 1380), random.randint(3, 8)
        d.ellipse([x - r, y - r, x + r, y + r], fill="#55707f")
    pill(d, "Read alouds", 95, WOOD, INK, sans(30, 800))
    y = block(d, "Snow day and nature read alouds", serif(80), WHITE, 0, 160, 860, 1.1, True, W / 2)
    books = [
        ("The Snowy Day", "Peter explores his city after the first snow.", "Ages 2 to 5"),
        ("The Mitten", "One woodland animal after another squeezes in.", "Ages 2 to 5"),
        ("Tap the Magic Tree", "Tap, rub and shake the pages through the seasons.", "Ages 2 to 5"),
        ("Planting a Rainbow", "A garden in every color of the rainbow.", "Ages 2 to 5"),
    ]
    y += 40
    for t, s, a in books:
        top, bot = y, y + 196
        d.rounded_rectangle([70, top, 930, bot], radius=22, fill=SNOW)
        d.ellipse([52, top + 80, 88, top + 116], fill=NAVY)
        d.ellipse([912, top + 80, 948, top + 116], fill=NAVY)
        for yy in range(top + 18, bot - 10, 22):
            d.line([740, yy, 740, yy + 10], fill="#b8c6cf", width=3)
        d.text((115, top + 34), t, font=serif(46, 800), fill=INK)
        block(d, s, sans(29, 600), MUTED, 115, top + 100, 600, 1.2)
        d.text((835, (top + bot) / 2), a.replace(" to ", "\nto "), font=sans(30, 900), fill=TEAL, anchor="mm", align="center")
        y = bot + 30
    footer(d, WOOD, INK)
    return im


# Pin 48: animal read alouds by age (timeline)
def pin48():
    im = Image.new("RGB", (W, H), PINK); d = ImageDraw.Draw(im)
    pill(d, "Animal read alouds", 95, RED, WHITE, sans(30, 800))
    y = block(d, "Where to start at 2, and what to add at 3", serif(78), INK, 0, 160, 860, 1.12, True, W / 2)
    y += 60
    lx = 130
    d.line([lx, y + 30, lx, y + 30 + 100*2 + 128*5 + 20], fill=RED, width=8)
    groups = [
        ("Start at 2", [("Dear Zoo", "Lift the flaps to find each animal."),
                         ("Where's Spot?", "Look behind doors and under beds."),
                         ("Little Blue Truck", "A friendly truck and farm animals."),
                         ("Bear Snores On", "A party in a sleeping bear's cave.")]),
        ("Add at 3", [("Giraffes Can't Dance", "Gerald finds his own way to dance.")]),
    ]
    for g, items in groups:
        d.ellipse([lx - 34, y, lx + 34, y + 68], fill=RED)
        d.text((200, y + 34), g, font=serif(52, 800), fill=RED_D, anchor="lm")
        y += 100
        for t, s in items:
            d.ellipse([lx - 12, y + 16, lx + 12, y + 40], fill=WHITE, outline=RED, width=5)
            d.text((200, y), t, font=sans(40, 900), fill=INK)
            block(d, s, sans(30, 600), MUTED, 200, y + 52, 720, 1.2)
            y += 128
        y += 20
    footer(d, RED_D, WHITE)
    return im


# Pin 53: counting books (ten dots header)
def pin53():
    im = Image.new("RGB", (W, H), CREAM); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 560], fill=RED)
    for i in range(10):
        cx = 180 + (i % 5) * 160; cy = 100 + (i // 5) * 130
        d.ellipse([cx - 46, cy - 46, cx + 46, cy + 46], fill=INK if i < 7 else "#d59c84")
    block(d, "Counting books that make numbers fun", serif(76), WHITE, 0, 330, 880, 1.1, True, W / 2)
    books = [
        ("The Very Hungry Caterpillar", "Counting and the days of the week."),
        ("Ten Black Dots", "Count 1 to 10 with everyday things."),
        ("Ten Little Fingers and Ten Little Toes", "Gentle counting rhymes for the littlest."),
        ("Five Little Monkeys Jumping on the Bed", "Count down from five, with giggles."),
    ]
    y = 610
    for i, (t, s) in enumerate(books):
        d.text((110, y + 4), str(i + 1), font=serif(70, 900), fill=RED, anchor="mt")
        ty = block(d, t, sans(38, 900), INK, 180, y, 750, 1.15)
        sy = block(d, s, sans(30, 600), MUTED, 180, ty + 4, 750, 1.2)
        y = sy + 26
        if i < 3:
            d.line([180, y, 930, y], fill="#e2d8c9", width=3)
            y += 28
    block(d, "Read one, then count real things at snack time.", sans(32, 800), TEAL, 0, y + 20, 860, 1.2, True, W / 2)
    footer(d)
    return im


# Pin 54: what curriculum really costs (receipt)
def pin54():
    im = Image.new("RGB", (W, H), SAGE); d = ImageDraw.Draw(im)
    y = block(d, "What preschool curriculum costs beyond the price tag", serif(70), WHITE, 0, 60, 880, 1.1, True, W / 2)
    top = y + 40; L, R = 110, 890
    bot = 1330
    d.rectangle([L, top, R, bot], fill=WHITE)
    for x in range(L, R, 40):
        d.polygon([(x, bot), (x + 20, bot + 22), (x + 40, bot)], fill=WHITE)
    mono = sans(30, 700)
    yy = top + 40
    d.text((W / 2, yy), "PRESCHOOL AT HOME", font=sans(34, 900), fill=INK, anchor="mt"); yy += 56
    d.text((W / 2, yy), "the extras nobody lists up front", font=sans(28, 600), fill=MUTED, anchor="mt"); yy += 60
    def dash(y):
        for x in range(L + 30, R - 30, 24):
            d.line([x, y, x + 12, y], fill="#c9c2b8", width=3)
    dash(yy); yy += 34
    rows = [
        ("The program itself", "the price you see"),
        ("Printing and paper", "PDF guides run 160 to 314 pages"),
        ("Art supplies", "crayons, paint, glue, kid scissors"),
        ("Picture books", "most programs use a book list"),
        ("Hands on extras", "seeds, playing cards and more"),
    ]
    for t, s in rows:
        d.text((L + 40, yy), t, font=sans(36, 900), fill=INK)
        d.text((R - 40, yy + 4), "+", font=sans(40, 900), fill=RED, anchor="rt")
        d.text((L + 40, yy + 50), s, font=mono, fill=MUTED)
        yy += 112
    dash(yy); yy += 34
    d.text((L + 40, yy), "TOTAL", font=sans(40, 900), fill=INK)
    d.text((R - 40, yy), "more than the sticker", font=sans(36, 900), fill=RED, anchor="rt"); yy += 80
    block(d, "Save: read the parent guide on a tablet, print only the kid pages, and check the library first.", sans(30, 700), TEAL, 0, yy, 700, 1.25, True, W / 2)
    footer(d)
    return im


# Pin 55: math toys ages 2 to 5 (staircase)
def pin55():
    im = Image.new("RGB", (W, H), BLUE_SOFT); d = ImageDraw.Draw(im)
    pill(d, "Learning toys", 95, NAVY, WHITE, sans(30, 800))
    y = block(d, "First math toys, no worksheets needed", serif(80), INK, 0, 160, 860, 1.1, True, W / 2)
    steps = [
        ("Ages 2 to 3", "Shape Sorting Cube", "Shapes, colors, problem solving", BLUE),
        ("Ages 2 to 3", "Snap-n-Learn Matching Dinos", "Match colors, snap together", SAGE),
        ("Ages 3 to 5", "Mini Muffin Match Up", "Sort and count with tongs", WOOD),
        ("Ages 3 to 5", "Pattern Blocks and Boards", "Shapes and copying patterns", RED),
    ]
    base = 1350; stepw = 215; h0 = 180
    for i, (a, t, s, col) in enumerate(steps):
        x0 = 70 + i * stepw; x1 = x0 + stepw - 12
        top = base - h0 - i * 110
        d.rectangle([x0, top, x1, base], fill=col)
        d.text(((x0 + x1) / 2, top + 30), a.replace("Ages ", ""), font=sans(30, 900), fill=WHITE, anchor="mt")
    # labels above steps, stacked list
    y += 40
    for i, (a, t, s, col) in enumerate(steps):
        d.rounded_rectangle([70, y, 100, y + 30], radius=8, fill=col)
        d.text((125, y - 8), t, font=sans(38, 900), fill=INK)
        d.text((125, y + 44), s + "  ·  " + a, font=sans(29, 600), fill=MUTED)
        y += 108
    footer(d, NAVY, WHITE)
    return im


os.makedirs(OUT, exist_ok=True)
for name, fn in [("44-snow-day-and-nature-read-alouds.png", pin44),
                 ("48-animal-read-alouds-by-age.png", pin48),
                 ("53-counting-books.png", pin53),
                 ("54-curriculum-costs-beyond-price-tag.png", pin54),
                 ("55-first-math-toys.png", pin55)]:
    fn().save(os.path.join(OUT, name), optimize=True)
    print(name)
