class DemoClass:
    """Demonstrate class vs instance attributes and a fixed-return method.

    ``class_attr`` and ``method`` live on ``DemoClass.__dict__``, whereas
    ``instance_attr`` lives on each instance's ``__dict__``. ``method()``
    always returns ``"This is a method"`` rather than ``self.instance_attr``.
    """

    class_attr = "This is a class attribute"

    def __init__(self):
        self.instance_attr = "This is an instance attribute"

    def method(self):
        return "This is a method"


print(DemoClass.__dict__)
demo_object = DemoClass()
print(demo_object.__dict__)
