import tensorflow as tf
import numpy as np
import cv2


def make_gradcam_heatmap(img_array, model, last_conv_layer_name):

    # Apply preprocessing layers exactly as during inference
    x = model.get_layer("sequential_1")(img_array)
    x = model.get_layer("rescaling")(x)

    base_model = model.get_layer("densenet121")

    last_conv_layer = base_model.get_layer(last_conv_layer_name)

    # DenseNet feature extractor
    grad_model = tf.keras.models.Model(
        inputs=base_model.input,
        outputs=[
            last_conv_layer.output,
            base_model.output
        ]
    )

    with tf.GradientTape() as tape:

        conv_outputs, features = grad_model(x)

        tape.watch(conv_outputs)

        # Pass through classifier manually
        gap = model.get_layer("global_average_pooling2d")(features)

        drop1 = model.get_layer("dropout")(gap, training=False)

        dense = model.get_layer("dense")(drop1)

        drop2 = model.get_layer("dropout_1")(dense, training=False)

        predictions = model.get_layer("dense_1")(drop2)

        loss = predictions[:, 0]

    grads = tape.gradient(loss, conv_outputs)

    pooled_grads = tf.reduce_mean(grads, axis=(0, 1, 2))

    conv_outputs = conv_outputs[0]

    heatmap = tf.reduce_sum(
        conv_outputs * pooled_grads,
        axis=-1
    )

    heatmap = tf.maximum(heatmap, 0)

    max_value = tf.reduce_max(heatmap)

    if max_value > 0:
        heatmap /= max_value

    return heatmap.numpy()


def save_gradcam(img_path, heatmap, output_path):

    img = cv2.imread(img_path)

    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

    heatmap = cv2.resize(
        heatmap,
        (img.shape[1], img.shape[0])
    )

    heatmap = np.uint8(255 * heatmap)

    heatmap = cv2.applyColorMap(
        heatmap,
        cv2.COLORMAP_JET
    )

    heatmap = cv2.cvtColor(
        heatmap,
        cv2.COLOR_BGR2RGB
    )

    superimposed = cv2.addWeighted(
        img,
        0.6,
        heatmap,
        0.4,
        0
    )

    cv2.imwrite(
        output_path,
        cv2.cvtColor(superimposed, cv2.COLOR_RGB2BGR)
    )