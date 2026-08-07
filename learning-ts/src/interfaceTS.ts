type Order = {
    id: number;
    quantity: number;
}

class Chai implements Order {
    id = 1;
    quantity = 12;
}

interface CupSize {
    size: string
}

class ChaiCup implements CupSize {
    size: "large" = 'large';
}


type Config = {
    readonly appName: string
    version: number
}

const cfg : Config = {
    appName: "Test",
    version: 1
}

type BaseChai = { name: string, price: number }
type Ingredients = { ingredients: string[] }
type MasalaChai = BaseChai & Ingredients;


type Cup = { size: string }
let smallCup: Cup = { size: "200ml" }

type BigCup = { size: string, material: "steel" | "plastic" }
let bigCup:BigCup = { size: "400ml", material: "plastic" }

smallCup = bigCup;

