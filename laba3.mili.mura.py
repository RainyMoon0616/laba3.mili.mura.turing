from time import perf_counter

CALL_UP = "CALL_UP"
CALL_DOWN = "CALL_DOWN"
ARRIVED = "ARRIVED"
TIMER = "TIMER"


class MooreMachine:
    def __init__(self, initial="S0"):
        self.state = initial

        self.transitions = {
            "S0": {CALL_UP: "S1", CALL_DOWN: "S2", ARRIVED: "S3", TIMER: "S0"},
            "S1": {CALL_UP: "S1", CALL_DOWN: "S1", ARRIVED: "S3", TIMER: "S1"},
            "S2": {CALL_UP: "S2", CALL_DOWN: "S2", ARRIVED: "S3", TIMER: "S2"},
            "S3": {CALL_UP: "S3", CALL_DOWN: "S3", ARRIVED: "S3", TIMER: "S0"},
        }

        self.outputs = {
            "S0": "стоять, двери закрыты",
            "S1": "двигаться вверх",
            "S2": "двигаться вниз",
            "S3": "двери открыты",
        }

    def process(self, event):
        if event not in self.transitions[self.state]:
            raise ValueError(f"Недопустимое событие: {event}")
        self.state = self.transitions[self.state][event]

    def get_output(self):
        return self.outputs[self.state]

    def reset(self, initial="S0"):
        self.state = initial


class MealyMachine:
    def __init__(self, initial="S0"):
        self.state = initial

        self.transitions = {
            ("S0", CALL_UP): ("S1", "начать движение вверх"),
            ("S0", CALL_DOWN): ("S2", "начать движение вниз"),
            ("S0", ARRIVED): ("S3", "открыть двери"),
            ("S0", TIMER): ("S0", "ожидать"),

            ("S1", CALL_UP): ("S1", "продолжать вверх"),
            ("S1", CALL_DOWN): ("S1", "игнорировать вызов вниз"),
            ("S1", ARRIVED): ("S3", "открыть двери"),
            ("S1", TIMER): ("S1", "продолжать вверх"),

            ("S2", CALL_UP): ("S2", "игнорировать вызов вверх"),
            ("S2", CALL_DOWN): ("S2", "продолжать вниз"),
            ("S2", ARRIVED): ("S3", "открыть двери"),
            ("S2", TIMER): ("S2", "продолжать вниз"),

            ("S3", CALL_UP): ("S3", "двери уже открыты"),
            ("S3", CALL_DOWN): ("S3", "двери уже открыты"),
            ("S3", ARRIVED): ("S3", "двери уже открыты"),
            ("S3", TIMER): ("S0", "закрыть двери"),
        }

    def process(self, event):
        key = (self.state, event)
        if key not in self.transitions:
            raise ValueError(f"Недопустимое событие: {event}")

        self.state, action = self.transitions[key]
        return action

    def reset(self, initial="S0"):
        self.state = initial


class TuringMachine:
    def __init__(self):
        self.blank = "_"
        self.halt = "qH"

        self.transitions = {
            # q0: стоим на этаже
            ("q0", "U"): ("q1", "u", "R"),
            ("q0", "D"): ("q2", "d", "R"),
            ("q0", "A"): ("q3", "o", "R"),
            ("q0", "T"): ("q0", "w", "R"),

            # q1: едем вверх
            ("q1", "U"): ("q1", "u", "R"),
            ("q1", "D"): ("q1", "w", "R"),
            ("q1", "A"): ("q3", "o", "R"),
            ("q1", "T"): ("q1", "u", "R"),

            # q2: едем вниз
            ("q2", "U"): ("q2", "w", "R"),
            ("q2", "D"): ("q2", "d", "R"),
            ("q2", "A"): ("q3", "o", "R"),
            ("q2", "T"): ("q2", "d", "R"),

            # q3: двери открыты
            ("q3", "U"): ("q3", "w", "R"),
            ("q3", "D"): ("q3", "w", "R"),
            ("q3", "A"): ("q3", "w", "R"),
            ("q3", "T"): ("q0", "c", "R"),
        }

    def run(self, input_symbols):
        tape = list(input_symbols) + [self.blank]
        head = 0
        state = "q0"
        steps = 0

        while state != self.halt:
            symbol = tape[head] if 0 <= head < len(tape) else self.blank
            key = (state, symbol)

            if key not in self.transitions:
                break

            next_state, write_symbol, move = self.transitions[key]
            tape[head] = write_symbol
            state = next_state

            if move == "R":
                head += 1
            elif move == "L":
                head -= 1

            if head >= len(tape):
                tape.append(self.blank)
            if head < 0:
                tape.insert(0, self.blank)
                head = 0

            steps += 1
            if steps > 1_000_000:
                raise RuntimeError("Слишком много шагов")

        return "".join(tape[:len(input_symbols)])


def run_benchmark(n=10000):
    pattern = [CALL_UP, ARRIVED, TIMER, CALL_DOWN, ARRIVED, TIMER]
    events = (pattern * (n // len(pattern) + 1))[:n]

    moore = MooreMachine()
    start = perf_counter()
    for event in events:
        moore.process(event)
        _ = moore.get_output()
    moore_time = perf_counter() - start

    mealy = MealyMachine()
    start = perf_counter()
    for event in events:
        _ = mealy.process(event)
    mealy_time = perf_counter() - start

    print(f"Событий: {n}")
    print(f"Мур:  {moore_time:.6f} с")
    print(f"Мили: {mealy_time:.6f} с")
    print(f"Быстрее: {'Мили' if mealy_time < moore_time else 'Мур'}")


if __name__ == "__main__":
    run_benchmark(10000)

    tm = TuringMachine()
    result = tm.run(list("UATDAT"))
    print("Результат на ленте:", result)