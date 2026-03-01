import tkinter as tk
from tkinter import ttk, messagebox
import heapq
import math
import random
import time


GRID_SIZE = 25
COLORS = {
    'empty': 'white',
    'wall': '#34495e',
    'start': '#2ecc71',
    'end': '#e74c3c',
    'path': '#3498db',
    'visited': '#f1c40f',
    'agent': '#9b59b6'
}

class Cell:
    def __init__(self, r, c):
        self.r = r
        self.c = c
        self.is_wall = False
        self.is_start = False
        self.is_end = False
        
       
        self.g = float('inf')
        self.h = 0
        self.f = float('inf')
        self.parent = None

    def __lt__(self, other):
        return self.f < other.f

class PathfinderApp:
    def __init__(self, root):
        self.root = root
        self.root.title("AI Pathfinding: A* vs GBFS - Dynamic Challenge")
        self.root.geometry("950x750")

        
        self.rows = 20
        self.cols = 20
        self.grid = []
        self.start_node = None
        self.end_node = None
        self.is_running = False
        self.is_moving = False
        self.current_path = []
        self.agent_pos = None
        
     
        self.stats = {'visited': 0, 'cost': 0, 'time': 0}
        self.steps_taken = 0

        self.setup_ui()
        self.create_grid()

    def setup_ui(self):
      
        self.ctrl_frame = ttk.Frame(self.root, padding=10)
        self.ctrl_frame.pack(side=tk.TOP, fill=tk.X)

       
        ttk.Label(self.ctrl_frame, text="Rows:").grid(row=0, column=0)
        self.ent_r = ttk.Entry(self.ctrl_frame, width=4)
        self.ent_r.insert(0, "20")
        self.ent_r.grid(row=0, column=1, padx=5)

        ttk.Label(self.ctrl_frame, text="Cols:").grid(row=0, column=2)
        self.ent_c = ttk.Entry(self.ctrl_frame, width=4)
        self.ent_c.insert(0, "20")
        self.ent_c.grid(row=0, column=3, padx=5)
        
        ttk.Button(self.ctrl_frame, text="Set Size", command=self.create_grid).grid(row=0, column=4, padx=10)

        
        ttk.Label(self.ctrl_frame, text="Algo:").grid(row=0, column=5)
        self.algo_var = tk.StringVar(value="A*")
        ttk.Radiobutton(self.ctrl_frame, text="A*", variable=self.algo_var, value="A*").grid(row=0, column=6)
        ttk.Radiobutton(self.ctrl_frame, text="GBFS", variable=self.algo_var, value="GBFS").grid(row=0, column=7)

       
        ttk.Label(self.ctrl_frame, text="Heur:").grid(row=0, column=8)
        self.heur_var = tk.StringVar(value="Manhattan")
        ttk.Radiobutton(self.ctrl_frame, text="Manh", variable=self.heur_var, value="Manhattan").grid(row=0, column=9)
        ttk.Radiobutton(self.ctrl_frame, text="Euc", variable=self.heur_var, value="Euclidean").grid(row=0, column=10)

        ttk.Button(self.ctrl_frame, text="Gen Maze", command=self.generate_maze).grid(row=0, column=11, padx=10)

        
        ttk.Label(self.ctrl_frame, text="Edit:").grid(row=0, column=12, padx=10)
        self.edit_mode = tk.StringVar(value="Wall")
        ttk.Radiobutton(self.ctrl_frame, text="Wall", variable=self.edit_mode, value="Wall").grid(row=0, column=13)
        ttk.Radiobutton(self.ctrl_frame, text="Start", variable=self.edit_mode, value="Start").grid(row=0, column=14)
        ttk.Radiobutton(self.ctrl_frame, text="End", variable=self.edit_mode, value="End").grid(row=0, column=15)

      
        self.canvas = tk.Canvas(self.root, bg='white')
        self.canvas.pack(pady=10)
        self.canvas.bind("<Button-1>", self.handle_click)

        
        self.act_frame = ttk.Frame(self.root, padding=5)
        self.act_frame.pack(side=tk.TOP)
        
        ttk.Button(self.act_frame, text="Run Search", command=self.run_search).pack(side=tk.LEFT, padx=5)
        ttk.Button(self.act_frame, text="Dynamic Mode", command=self.start_dynamic_mode).pack(side=tk.LEFT, padx=5)
        ttk.Button(self.act_frame, text="Stop", command=self.stop).pack(side=tk.LEFT, padx=5)

       
        self.dash = ttk.Label(self.root, text="Ready", font=("Consolas", 11), padding=10)
        self.dash.pack(side=tk.BOTTOM, fill=tk.X)

    def create_grid(self):
        try:
            self.rows = int(self.ent_r.get())
            self.cols = int(self.ent_c.get())
        except:
            return

        self.stop()
        self.canvas.config(width=self.cols*GRID_SIZE, height=self.rows*GRID_SIZE)
        self.grid = [[Cell(r,c) for c in range(self.cols)] for r in range(self.rows)]
        
        
        self.start_node = self.grid[1][1]
        self.start_node.is_start = True
        self.end_node = self.grid[self.rows-2][self.cols-2]
        self.end_node.is_end = True
        
        self.draw()
        self.dash.config(text="Grid Ready.")

    def draw(self):
        self.canvas.delete("all")
        for r in range(self.rows):
            for c in range(self.cols):
                cell = self.grid[r][c]
                color = COLORS['empty']
                if cell.is_wall: color = COLORS['wall']
                elif cell.is_start: color = COLORS['start']
                elif cell.is_end: color = COLORS['end']
                elif cell in self.current_path: color = COLORS['path']
                
                x1, y1 = c*GRID_SIZE, r*GRID_SIZE
                x2, y2 = x1+GRID_SIZE, y1+GRID_SIZE
                self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline='#bdc3c7')

               
                if self.is_moving and self.agent_pos == cell:
                    self.canvas.create_oval(x1+5, y1+5, x2-5, y2-5, fill=COLORS['agent'])

    def handle_click(self, e):
        """Handles clicks based on selected Edit Mode"""
        if self.is_moving: return
        
        c, r = e.x // GRID_SIZE, e.y // GRID_SIZE
        if 0 <= r < self.rows and 0 <= c < self.cols:
            cell = self.grid[r][c]
            mode = self.edit_mode.get()
            
            if mode == "Wall":
               
                if not cell.is_start and not cell.is_end:
                    cell.is_wall = not cell.is_wall
            
            elif mode == "Start":
                
                self.start_node.is_start = False
                
                if cell != self.end_node:
                    self.start_node = cell
                    self.start_node.is_start = True
                else:
                    
                    self.start_node = self.grid[1][1] 
                    self.start_node.is_start = True
            
            elif mode == "End":
                
                self.end_node.is_end = False
                
                if cell != self.start_node:
                    self.end_node = cell
                    self.end_node.is_end = True
                else:
                    self.end_node = self.grid[self.rows-2][self.cols-2]
                    self.end_node.is_end = True

            self.current_path = [] 
            self.draw()

    def toggle_wall(self, e):
        
        self.handle_click(e)

    def generate_maze(self):
        self.stop()
        for r in range(self.rows):
            for c in range(self.cols):
                if not self.grid[r][c].is_start and not self.grid[r][c].is_end:
                    self.grid[r][c].is_wall = random.random() < 0.3
        self.draw()

    def update_stats(self):
        txt = f"Steps: {self.steps_taken} | Visited: {self.stats['visited']} | Cost: {self.stats['cost']} | Time: {self.stats['time']}ms"
        self.dash.config(text=txt)

   

    def heuristic(self, a, b):
        if self.heur_var.get() == "Manhattan":
            return abs(a.r - b.r) + abs(a.c - b.c)
        return math.sqrt((a.r-b.r)**2 + (a.c-b.c)**2)

    def get_neighbors(self, cell):
        res = []
        for dr, dc in [(-1,0),(1,0),(0,-1),(0,1)]:
            nr, nc = cell.r + dr, cell.c + dc
            if 0 <= nr < self.rows and 0 <= nc < self.cols:
                if not self.grid[nr][nc].is_wall:
                    res.append(self.grid[nr][nc])
        return res

    def solve(self):
        
        for r in self.grid:
            for c in r:
                c.g = float('inf')
                c.f = float('inf')
                c.parent = None
        
        start = self.start_node
        end = self.end_node
        
        pq = []
        heapq.heappush(pq, start)
        start.g = 0
        start.h = self.heuristic(start, end)
        start.f = start.h if self.algo_var.get() == "GBFS" else start.g + start.h
        
        count = 0
        t0 = time.time()
        
        while pq:
            curr = heapq.heappop(pq)
            count += 1
            if curr == end: break
            
            for nb in self.get_neighbors(curr):
                tg = curr.g + 1
                tf = 0
                h = self.heuristic(nb, end)
                
                if self.algo_var.get() == "A*":
                    tf = tg + h
                else:
                    tf = h 
                
                if tf < nb.f:
                    nb.parent = curr
                    nb.g = tg
                    nb.h = h
                    nb.f = tf
                    heapq.heappush(pq, nb)
        
        
        path = []
        c = end
        while c:
            path.append(c)
            c = c.parent
        path.reverse()
        
        self.stats['visited'] = count
        self.stats['cost'] = end.g if end.g != float('inf') else -1
        self.stats['time'] = round((time.time()-t0)*1000, 2)
        
        return path

    

    def run_search(self):
        if self.is_moving: return
        self.steps_taken = 0
        self.current_path = self.solve()
        self.draw()
        self.update_stats()
        if not self.current_path or self.current_path[0] != self.start_node:
            messagebox.showwarning("No Path", "Goal unreachable!")

    def stop(self):
        self.is_running = False
        self.is_moving = False
        self.dash.config(text="Stopped.")


    def start_dynamic_mode(self):
        if self.is_moving: return
        self.stop()
        self.is_moving = True
        self.steps_taken = 0
        
        self.agent_pos = self.start_node
        self.current_path = self.solve()
        
        if not self.current_path or self.current_path[0] != self.start_node:
            messagebox.showerror("Error", "No initial path possible!")
            self.is_moving = False
            return
            
        self.dash.config(text="Dynamic Mode: ON")
        self.dynamic_loop()

    def dynamic_loop(self):
        if not self.is_moving: return

        if self.agent_pos == self.end_node:
            self.is_moving = False
            messagebox.showinfo("Win", f"Agent Reached Goal in {self.steps_taken} steps!")
            return

        
        blocked = False
        for cell in self.current_path:
            if cell.is_wall:
                blocked = True
                break
        
        if blocked:
            new_path = self.solve_from(self.agent_pos, self.end_node)
            
            if not new_path or new_path[0] != self.agent_pos:
                self.is_moving = False
                messagebox.showwarning("Blocked", "Path completely blocked! Agent stuck.")
                return
            
            self.current_path = new_path
            self.draw()
            self.root.update()
            self.root.after(150)

        if len(self.current_path) > 1:
            next_step = self.current_path[1]
            self.agent_pos = next_step
            self.current_path.pop(0) 
            self.steps_taken += 1
            
            self.draw()
            self.update_stats()
            
            self.spawn_obstacles()
            
            self.root.after(100, self.dynamic_loop)
        else:
            self.is_moving = False

    def solve_from(self, start, end):
        for r in self.grid:
            for c in r:
                c.g = float('inf')
                c.f = float('inf')
                c.parent = None
        
        pq = []
        heapq.heappush(pq, start)
        start.g = 0
        start.f = 0
        
        count = 0
        t0 = time.time()

        while pq:
            curr = heapq.heappop(pq)
            count += 1
            if curr == end: break
            
            for nb in self.get_neighbors(curr):
                tg = curr.g + 1
                h = self.heuristic(nb, end)
                tf = (tg + h) if self.algo_var.get() == "A*" else h
                
                if tf < nb.f:
                    nb.parent = curr
                    nb.g = tg
                    nb.f = tf
                    heapq.heappush(pq, nb)
        
        path = []
        c = end
        while c:
            path.append(c)
            c = c.parent
        path.reverse()

        self.stats['visited'] = count
        self.stats['cost'] = end.g if end.g != float('inf') else -1
        self.stats['time'] = round((time.time()-t0)*1000, 2)
        
        return path

    def spawn_obstacles(self):
        targets = []
        next_pos = None
        if len(self.current_path) > 1:
            next_pos = self.current_path[1]

        for r in range(self.rows):
            for c in range(self.cols):
                cell = self.grid[r][c]
                if not cell.is_wall and not cell.is_start and not cell.is_end:
                    if cell != self.agent_pos and cell != next_pos:
                        targets.append(cell)
        
        if targets:
            for _ in range(3):
                if random.random() < 0.3: 
                    r_idx = random.randint(0, len(targets)-1)
                    targets[r_idx].is_wall = True

if __name__ == "__main__":
    root = tk.Tk()
    app = PathfinderApp(root)
    root.mainloop()