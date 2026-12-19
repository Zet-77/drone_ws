# drone_stack

Пакет ROS 2 Humble для безопасного программного прототипа автономного БПЛА.

Этот прототип не управляет реальным самолетом и не содержит кода обхода радиооборудования.

## Запуск

```bash
cd /home/barbarosa/drone_ws
source /opt/ros/humble/setup.bash
colcon build --symlink-install
source install/setup.bash
ros2 launch drone_stack drone_stack.launch.py
```

## Проверка реакций на связь

Без аутентифицированного heartbeat link_guard через 3 секунды объявит канал ненадежным.
mission_supervisor переключится в `safe_return` и остановит штатную velocity-команду.

```bash
ros2 topic pub -r 1 /link/heartbeat std_msgs/String "{data: authenticated}"
ros2 topic echo /link/trusted
ros2 topic echo /mission/status
```

## Следующий шаг

Для реального полетного контроллера сначала интегрируйте MAVLink через MAVSDK и геозаграждение.
Для защищенной связи используйте взаимную аутентификацию, аутентифицированное шифрование,
sequence numbers для защиты от replay-атак и аппаратный безопасный модуль ключей.

## Проверка зрения на реальных или записанных кадрах

Подать реальное видео в тот же ROS-топик, который в дальнейшем получит камера Gazebo:

```bash
ros2 launch drone_stack video_vision.launch.py \
  source:=/absolute/path/video.mp4
```

Для загрузки модели Ultralytics:

```bash
ros2 launch drone_stack video_vision.launch.py \
  source:=/absolute/path/video.mp4 \
  model:=/absolute/path/model.pt
```

Наблюдать кадры и обнаружения:

```bash
ros2 topic echo /vision/detections
ros2 run rqt_image_view rqt_image_view /camera/image_raw
```
