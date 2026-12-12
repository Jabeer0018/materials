x = "global"


def outer():
    def print_resolved_x():
        print(x)

    print_resolved_x()


outer()
