import torch
import torch.nn as nn

class PCOSUltrasoundModel(nn.Module):

    def __init__(
        self,
        input_features=(3, 224, 224),
        conv_features=[32, 64],
        conv_kernels=[3, 3],
        padding=["same", "same"],
        pool_kernels=[2, 2],
        pool_strides=[2, 2]
    ):

        super().__init__()

        self.features = nn.Sequential(

            nn.Conv2d(
                input_features[0],
                conv_features[0],
                kernel_size=conv_kernels[0],
                padding=padding[0]
            ),
            nn.ReLU(),
            nn.BatchNorm2d(conv_features[0]),
            nn.MaxPool2d(
                kernel_size=pool_kernels[0],
                stride=pool_strides[0]
            ),

            nn.Conv2d(
                conv_features[0],
                conv_features[1],
                kernel_size=conv_kernels[1],
                padding=padding[1]
            ),
            nn.ReLU(),
            nn.BatchNorm2d(conv_features[1]),
            nn.MaxPool2d(
                kernel_size=pool_kernels[1],
                stride=pool_strides[1]
            )
        )


        h, w = input_features[1], input_features[2]

        for i in range(len(conv_features)):

            if padding[i] == "same":
                h = h
                w = w
            else:
                h = h - conv_kernels[i] + 1
                w = w - conv_kernels[i] + 1

            h = (h - pool_kernels[i]) // pool_strides[i] + 1
            w = (w - pool_kernels[i]) // pool_strides[i] + 1

        flatten_neurons = conv_features[-1] * h * w

        
        self.classifier = nn.Sequential(
            nn.Flatten(),

            nn.Linear(flatten_neurons, 128),
            nn.ReLU(),
            nn.Dropout(p=0.4),

            nn.Linear(128, 64),
            nn.ReLU(),
            nn.Dropout(p=0.4),
            
            nn.Linear(64, 1)
        )

    def forward(self, x):

        x = self.features(x)
        x = self.classifier(x)

        return x