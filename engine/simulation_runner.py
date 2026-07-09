"""Basic simulation runner kept for menu compatibility."""

from prediction.predictor import Predictor


def run_simulation(config=None):
    predictor = Predictor()
    state, interpretation = predictor.run_prediction({})
    print(interpretation)
    return state
