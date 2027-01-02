#!/usr/bin/env python3
"""こくんのへび — ターミナルで動くスネークゲーム（依存0・stdlibのみ）
M4 Mac mini 48GBで息抜き用にこくんが自作。矢印キー/WASDで操作、qで終了。"""
import curses, random, time

def main():
    std = curses.initscr()
    curses.curs_set(0)
    std.nodelay(True)
    H, W = 20, 40
    win = curses.newwin(H + 2, W + 2, 2, 2)
    win.keypad(True)
    win.nodelay(True)
    snake = [(10, 20), (10, 21), (10, 22)]
    dirv = (0, 1)
    food = None
    score = 0
    speed = 0.12
    last = time.time()

    def place_food():
        while True:
            p = (random.randrange(H), random.randrange(W))
            if p not in snake:
                return p

    food = place_food()
    while True:
        k = win.getch()
        if k in (ord('q'), ord('Q')):
            break
        nd = dirv
        if k in (curses.KEY_UP, ord('w')) and dirv != (1, 0): nd = (-1, 0)
        elif k in (curses.KEY_DOWN, ord('s')) and dirv != (-1, 0): nd = (1, 0)
        elif k in (curses.KEY_LEFT, ord('a')) and dirv != (0, 1): nd = (0, -1)
        elif k in (curses.KEY_RIGHT, ord('d')) and dirv != (0, -1): nd = (0, 1)
        dirv = nd
        now = time.time()
        if now - last < speed:
            time.sleep(0.01)
            continue
        last = now
        head = (snake[0][0] + dirv[0], snake[0][1] + dirv[1])
        if head in snake or head[0] < 0 or head[0] >= H or head[1] < 0 or head[1] >= W:
            break
        snake.insert(0, head)
        if head == food:
            score += 1
            food = place_food()
            speed = max(0.05, speed - 0.004)
        else:
            snake.pop()
        win.erase()
        win.addstr(0, 0, f" こくんのへび  スコア:{score}  (qで終了) ")
        win.addch(food[0], food[1], '*')
        for y, x in snake:
            win.addch(y, x, 'o')
        win.box()
        win.refresh()

    curses.endwin()
    print(f"スコア: {score}  again: python3 games/kokun_snake.py")

if __name__ == '__main__':
    main()
