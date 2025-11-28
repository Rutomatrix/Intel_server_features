#!/bin/bash

I2C_MUX_ADDR=0x72
MUX_SEL_BYTE=0x02
I2C_ADDR=0x24
INPUT_REG=0x12
DIR_REG=0x00
CONF_REG=0x0C

# select mux
i2cset -y 1 $I2C_MUX_ADDR 0x00 $MUX_SEL_BYTE &>/dev/null

# init expander
i2cset -y 1 $I2C_ADDR $DIR_REG 0x3f &>/dev/null
i2cset -y 1 $I2C_ADDR $CONF_REG 0xff &>/dev/null

# read input once
hexv=$(i2cget -y 1 $I2C_ADDR $INPUT_REG 2>/dev/null) || { echo "Read error"; exit; }
hexv=${hexv#0x}
decv=$((16#$hexv))
masked=$(( decv & 0x3F ))
bin6=$(printf "%06d" "$(echo "obase=2; $masked" | bc)")

case "$bin6" in
    111111) echo "server off" ;;
    110111) echo "shutdown" ;;
    110110) echo "hybernate" ;;
    110000) echo "active" ;;
    *)      echo "Unknown: $bin6" ;;
esac
