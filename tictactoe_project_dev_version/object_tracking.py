import pygame
import threading
import subprocess
import ast
import subprocess_utils as su

# Stop event for this module
ot_stop_event = threading.Event()

def continuous_cursor(shared_input, shared_output, data_locks, process=None):
    print("!!! OT Thread started !!! Ohayo sekai !!!")
    WIN_X = 800
    WIN_Y = 20
    WIN_WIDTH = 300
    WIN_HEIGHT = 300

    nb_params = 0
    safe_dict = {}
    cur_x,cur_y = (0,0)
    val_x = -1
    val_y = -1
    click = False

    while not ot_stop_event.is_set():

        # Accessing the values of the param_dict (shared_data) to make some calculations
        if data_locks[0].acquire(False):
            try:
                safe_dict = {}
                nb_params = len(shared_input) - 1
                for key,value in shared_input.items():
                    safe_dict[key] = value
            finally:
                data_locks[0].release()
        else:
            pass


        if process == None:
            cursor = pygame.mouse.get_pos()
            cur_x = (cursor[0] - WIN_X) / WIN_WIDTH if ((cursor[0] < WIN_WIDTH + WIN_X) and (cursor[0] > WIN_X)) else -1
            cur_y = (cursor[1] - WIN_Y) / WIN_HEIGHT if ((cursor[1] < WIN_HEIGHT + WIN_Y) and (cursor[1] > WIN_Y)) else -1
        else:
            data = su.monitor_ht_subprocess(process)
            if data != 0 and data != -1 and data != -2:
                if len(data)>0:
                    cur_x = float(data[0])#max(0,float(data[0]))
                    cur_y = float(data[1])#max(0,float(data[1]))
                    click = ast.literal_eval(data[2])
                    print(cur_y,cur_x,click)

        if nb_params > 0 and cur_y >= 0 and cur_x >= 0:
            val_y = int(cur_y * (nb_params))
            val_x = int(cur_x * safe_dict[val_y][0])
        else:
            val_y = -1
            val_x = -1

        # Modifying the output data safely
        if data_locks[1].acquire(False):
            try:
                shared_output['cursor_pos'] = (val_x, val_y)
                shared_output['click'] = click
                if val_y >= 0:
                    shared_output['warp_pos'] = safe_dict[val_y][1]
                    
            finally:
                data_locks[1].release()
        else:
            pass


    print("OT Thread terminated gracefully :')")


