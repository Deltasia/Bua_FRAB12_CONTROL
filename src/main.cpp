#include <Arduino.h>
#include <micro_ros_arduino.h>
#include <rcl/rcl.h>
#include <rclc/rclc.h>
#include <rcl/error_handling.h>
#include <rclc/executor.h>
#include <geometry_msgs/msg/twist.h>

extern "C" {
    int __locale_ctype_ptr = 0;
}

class Motor {
private:
    int pin_pwm;
    int pin_dir;
public:
    Motor(int pwm, int dir) : pin_pwm(pwm), pin_dir(dir) {}
    void begin() {
        pinMode(pin_pwm, OUTPUT);
        pinMode(pin_dir, OUTPUT);
    }
    void setSpeed(float value) {
        value = constrain(value, -1.0, 1.0);
        analogWrite(pin_pwm, abs(value) * 255);
        digitalWrite(pin_dir, (value >= 0) ? HIGH : LOW);
    }
};

class MotorController {
private:
    Motor left;
    Motor right;
public:
    MotorController(int pwmL, int dirL, int pwmR, int dirR)
        : left(pwmL, dirL), right(pwmR, dirR) {}
    void begin() { left.begin(); right.begin(); }
    void drive(float v, float w) {
        float v_left = constrain(v - w, -1.0, 1.0);
        float v_right = constrain(v + w, -1.0, 1.0);
        left.setSpeed(v_left);
        right.setSpeed(v_right);
    }
};

rcl_subscription_t subscriber;
geometry_msgs__msg__Twist msg;
rclc_executor_t executor;
rclc_support_t support;
rcl_allocator_t allocator;
rcl_node_t node;

MotorController motors(5, 4, 6, 7);

void twist_callback(const void * msgin) {
    const geometry_msgs__msg__Twist * msg = (const geometry_msgs__msg__Twist *)msgin;
    motors.drive(msg->linear.x, msg->angular.z);
}

void setup() {
    set_microros_transports();
    motors.begin();

    allocator = rcl_get_default_allocator();
    rclc_support_init(&support, 0, NULL, &allocator);

    rclc_node_init_default(&node, "pico_sub_node", "", &support);

    rclc_subscription_init_default(
        &subscriber,
        &node,
        ROSIDL_GET_MSG_TYPE_SUPPORT(geometry_msgs, msg, Twist),
        "cmd_vel"
    );

    rclc_executor_init(&executor, &support.context, 1, &allocator);
    rclc_executor_add_subscription(&executor, &subscriber, &msg, &twist_callback, ON_NEW_DATA);
}

void loop() {
    rclc_executor_spin_some(&executor, RCL_MS_TO_NS(100));
}
