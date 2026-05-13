import contexttimer
import time


def timer(func):
    def wrapper(*args, **kwargs):
        with contexttimer.Timer() as t:
            result = func(*args, **kwargs)

        print(f"{func.__name__} took {t.elapsed:.6f} seconds")
        return result

    return wrapper


@timer
def sample_task():
    time.sleep(2)
    return "done"


sample_task()
