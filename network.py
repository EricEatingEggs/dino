import numpy as np
import random 
NUM_OUTPUTS = 4 #do nothing, jump, crouch, uncrouch

# Take in integers representing num inputs, number of layers, number of nodes per inner layer
class Neural_Network:
    def __init__(self, num_inputs, num_layers, num_nodes):
        self.const_layers = num_layers
        self.num_inputs = num_inputs
        self.nodes = num_nodes
        self.layers = []
        
        self.first_layer = Layer_Dense(self.num_inputs, self.nodes)
        #self.layers.append(self.first_layer) #initalize size of first layer (inputs)
        for i in range(self.const_layers):
               hidden_layer = Layer_Dense(self.nodes, self.nodes)
               self.layers.append(hidden_layer) #initilize size of middle layers (constant non growing size)

        self.final_layer = Layer_Dense(self.nodes, NUM_OUTPUTS) 
    def predict(self, inputs): #predict the final value
        prev_output = self.first_layer.forward(inputs)
        for i in range(self.const_layers):
            activate_prev = Activation_ReLU()
            prev_output = activate_prev.forward(prev_output)
            prev_output = self.layers[i].forward(prev_output)

        activate_last_hidden = Activation_ReLU()
        last_layer = activate_last_hidden.forward(prev_output)

        activate_last = Activation_Softmax()
        last_layer = self.final_layer.forward(last_layer)
        return activate_last.forward(last_layer)
    def copy(self):
        clone = Neural_Network(self.num_inputs, self.const_layers, self.nodes)
        clone.layers = []
        clone.first_layer = self.first_layer.copy()
        for i in range(self.const_layers):
            clone.layers.append(self.layers[i].copy())
        clone.final_layer = self.final_layer.copy()
        return clone
    def mutate(self):
        for (row, col), val  in np.ndenumerate(self.first_layer.weights):
            mutate_curr = random.randint(1,100)
            if mutate_curr == 1:
                self.first_layer.weights[row, col] += random.gauss(0, 0.25) #arbitrary scalling factor for mutations
        for i in range(self.const_layers):
            for (row, col), val in np.ndenumerate(self.layers[i].weights):
                mutate_curr = random.randint(1,100)
                if mutate_curr == 1:
                    self.layers[i].weights[row, col] += random.gauss(0, 0.25)
        for (row, col), val in np.ndenumerate(self.final_layer.weights):
            mutate_curr = random.randint(1,100)
            if mutate_curr == 1:
                self.final_layer.weights[row, col] += random.gauss(0, 0.25)




  
       
    
class Layer_Dense:
    def __init__(self, num_inputs, num_neurons):
        self.num_inputs = num_inputs
        self.num_neurons = num_neurons
        self.weights = np.random.randn(num_inputs, num_neurons)
        self.biases = np.zeros((1,num_neurons))
    def forward(self, inputs):
        return np.dot(inputs, self.weights)+self.biases
    def copy(self):
        copy = Layer_Dense(self.num_inputs, self.num_neurons)
        copy.weights = self.weights.copy()
        copy.biases = self.biases.copy()
        return copy
class Activation_ReLU:
    def forward(self, inputs):
        return np.maximum(0, inputs)
class Activation_Softmax:
    def forward(self, inputs):
        exp_values = np.exp(inputs - np.max(inputs, axis=1, keepdims=True))
        probabilities = exp_values / np.sum(exp_values, axis=1, keepdims=True)
        return probabilities

test_input = np.array([0.39, 0.47, 0.25])

network = Neural_Network(3, 4, 5)

        