import threading
import time
import schedule

# schedule_dict = {
#     '2024-03-23': '13:40',
#     '2024-03-26': '11:30',
#     '2024-03-27': '09:00'
# }
# def create_schedule(schedule_dict, job):
#     for date, time_str in schedule_dict.items():
#         print(date, time_str)
#         schedule.every().day.at(time_str).do(job).tag(date)

# def run_schedule():
#     while True:
#         schedule.run_pending()
#         time.sleep(1)

# def start_schedule(schedule_dict, job):

#     print('------------job', job)
#     create_schedule(schedule_dict, job)
#     schedule_thread = threading.Thread(target=run_schedule)
#     schedule_thread.start()