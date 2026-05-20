import pandas as pd

LENGTH = 100

# from utils.zmq_layer import ADDRESSES

class Memory:
    def __init__(self,addresses):
        self.df = pd.DataFrame()

        self.addresses = addresses

    @staticmethod
    def formatParams(address,data):
        return {f'{address}.{k}':v for k,v in data.items()}
        return {f'{address}.{k}':[v] for k,v in data.items()}

    def extractDataFromSignals(self,signals):
        base = {}
        for address in self.addresses:
            base |= Memory.formatParams(address,signals[address]['params'])
        return base

    def append(self,signals):
        data = self.extractDataFromSignals(signals)
        # print(data)
        self.df = pd.concat([self.df, pd.DataFrame([data])], ignore_index=True)

        self.popfirst()

    def getWindow(self):
            
        df_length = self.df.shape[0]

        if True or df_length < LENGTH:
            return self.df
        else:
            self.df = self.df.iloc[df_length-LENGTH:].reset_index(drop=True)

    def popfirst(self):
        df_length = self.df.shape[0]

        if df_length >= LENGTH:
            # print('popping')
            # print('before',self.df.shape)
            self.df = self.df.iloc[1:].reset_index(drop=True)

        # print(self.df.shape)
        # print(self.df)

    def sortMetrics(self):
        metrics = {address:[] for address in self.addresses}
        for c in self.df.columns:
            address,metric = c.split('.')
            metrics[address].append(metric)
        return metrics

    def getMetricsForAddress(self,address):
        return self.sortMetrics()[address]