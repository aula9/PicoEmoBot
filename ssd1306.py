import framebuf

class SSD1306_I2C(framebuf.FrameBuffer):
    def __init__(self, width, height, i2c, addr=0x3C):
        self.i2c = i2c
        self.addr = addr
        self.width = width
        self.pages = height // 8
        self.buffer = bytearray(width * self.pages)
        super().__init__(self.buffer, width, height, framebuf.MONO_VLSB)
        for cmd in (0xAE, 0x20, 0x00, 0x40, 0xA1, 0xA8, height - 1,
                    0xC8, 0xD3, 0x00, 0xDA, 0x12 if height == 64 else 0x02,
                    0xD5, 0x80, 0xD9, 0xF1, 0xDB, 0x30, 0x81, 0xFF,
                    0xA4, 0xA6, 0x8D, 0x14, 0xAF):
            self.command(cmd)
        self.fill(0)
        self.show()

    def command(self, cmd):
        self.i2c.writeto(self.addr, bytearray((0x80, cmd)))

    def show(self):
        for cmd in (0x21, 0, self.width - 1, 0x22, 0, self.pages - 1):
            self.command(cmd)
        self.i2c.writeto(self.addr, b'\x40' + self.buffer)
