
import sys
import queue
import threading
import time
import traceback
import types


class StepRunner:
    def __init__(self, code, funcs=None, hwc_funcs=None):
        self.code = code
        self.funcs = dict(funcs or {})
        self.hwc_funcs = set(hwc_funcs or [])

        self.events = queue.Queue()
        self.condition = threading.Condition()

        # Режим выполнения
        self.mode = "step"       # step или run
        self.step_allowed = False
        self.stopped = False
        self.started = False

        self.filename = "<runner>"
        self.main_code = compile(code, self.filename, "exec")

        # Собираем код основного скрипта и переданных функций
        self.trace_codes = {self.main_code}

        for obj in self.funcs.values():
            self._collect_codes(obj)

        self.thread = threading.Thread(
            target=self._run,
            daemon=True
        )

        self.step_done = threading.Event()
        self.step_done.set()

    def _collect_codes(self, obj):
        """Добавляет код функции и вложенных функций."""
        obj = getattr(obj, "__func__", obj)
        code = getattr(obj, "__code__", None)

        if code is None:
            return

        def collect(co):
            if co in self.trace_codes:
                return

            self.trace_codes.add(co)

            for const in co.co_consts:
                if isinstance(const, types.CodeType):
                    collect(const)

        collect(code)

    # ---------------- Управление ----------------

    def start(self):
        if self.started:
            raise RuntimeError("Runner уже запущен")

        self.started = True
        self.thread.start()

    def step(self):
        """Разрешает выполнить одну следующую строку."""
        with self.condition:
            self.mode = "step"
            self.step_allowed = True
            self.condition.notify_all()

    def resume(self):
        """Продолжает выполнение без остановок."""
        with self.condition:
            self.mode = "run"
            self.step_allowed = False
            self.condition.notify_all()

    def pause(self):
        """Останавливает выполнение на следующей строке."""
        with self.condition:
            self.mode = "step"
            self.step_allowed = False

    def stop(self):
        """Запрашивает остановку."""
        with self.condition:
            self.stopped = True
            self.condition.notify_all()

    # ---------------- Отладчик ----------------
    def _trace(self, frame, event, arg):
        if event in ("line", "return", "exception"):
            self.step_done.set()
        if event == "return":
            if frame.f_code.co_filename != self.filename and frame.f_code.co_name in self.hwc_funcs:
                self.events.put((
                    "hwc",
                    frame.f_code.co_name,
                    arg
                ))
            return None

        if event != "line":
            return self._trace

        if frame.f_code.co_filename != self.filename:
            return None

        self.events.put((
            "line",
            frame.f_lineno,
            frame.f_code.co_name
        ))

        with self.condition:
            while (
                self.mode == "step"
                and not self.step_allowed
                and not self.stopped
            ):
                self.condition.wait()

            if self.stopped:
                raise SystemExit

            if self.mode == "step":
                self.step_allowed = False
        self.step_done.clear()
        return self._trace

    # ---------------- Перехват вывода ----------------

    class Writer:
        def __init__(self, runner, name, original):
            self.runner = runner
            self.name = name
            self.original = original
            self.buffer = ""
            self.lock = threading.Lock()

        def write(self, text):
            if not text:
                return 0

            # Не перехватываем вывод основного потока
            if threading.current_thread() is not self.runner.thread:
                return self.original.write(text)

            with self.lock:
                self.buffer += text

                while "\n" in self.buffer:
                    line, self.buffer = self.buffer.split("\n", 1)
                    self.runner.events.put((
                        self.name,
                        line + "\n"
                    ))

            return len(text)

        def flush(self):
            if threading.current_thread() is not self.runner.thread:
                return self.original.flush()

            with self.lock:
                if self.buffer:
                    self.runner.events.put((
                        self.name,
                        self.buffer
                    ))
                    self.buffer = ""

        def isatty(self):
            return False

    # ---------------- Запуск кода ----------------

    def _run(self):
        old_stdout = sys.stdout
        old_stderr = sys.stderr
        old_trace = sys.gettrace()

        stdout = self.Writer(self, "output", old_stdout)
        stderr = self.Writer(self, "error_output", old_stderr)

        namespace = {
            "__name__": "__main__",
            **self.funcs
        }

        try:
            sys.stdout = stdout
            sys.stderr = stderr

            sys.settrace(self._trace)

            exec(self.main_code, namespace)

        except SystemExit:
            pass

        except Exception:
            self.events.put((
                "error",
                traceback.format_exc()
            ))

        finally:
            sys.settrace(old_trace)

            stdout.flush()
            stderr.flush()

            if sys.stdout is stdout:
                sys.stdout = old_stdout

            if sys.stderr is stderr:
                sys.stderr = old_stderr

            self.events.put(("finished", None))

    # ---------------- Получение событий ----------------

    def poll(self):
        """Возвращает все накопленные события."""
        result = []

        while True:
            try:
                result.append(self.events.get_nowait())
            except queue.Empty:
                break

        return result

# def tes(x):
#     a = x * 2
#     b = a + 5
#     return b
# 
# 
# runner = StepRunner("""
# import time
# x = 10
# y = tes(x)
# time.sleep(10)
# print(y)
# z = y + 100
# print(z)
# """, {
#     "tes": tes
# }, hwc_funcs={
#     "tes",
# })

# runner.start()

# # Выполняем по одной строке
# while runner.thread.is_alive() or not runner.events.empty():
#     for event in runner.poll():
#         print("EVENT:", event)

#     time.sleep(0.5)
#     runner.step()

#     # В реальном приложении вызывай runner.step()
#     # по нажатию кнопки.