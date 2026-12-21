"""Currency and producer filters must retain the individual warehouse cards."""



def producer_people(state, setup, codes):
    regions = setup.model("anor/mr/person/legal_person+add")["regions"]
    country, = [r[0] for r in regions if r[1] == "Узбекистан" and not r[2]]
    return [state.create_supplier(setup, code, details={"region_id": country}) for code in codes]
