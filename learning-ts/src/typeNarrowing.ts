type ChaiOrder = {
    type: string
     sugar: number
}

function isChaiOrder(obj:any):obj is ChaiOrder {
    return (
        typeof obj === "object" && obj != null &&
        typeof obj.type === "string" && typeof obj.sugar === "number"
    );
}

let arr:string[] = ["test"];


let someVariable:any = '10';
let numberLength = (someVariable as string).length;

type Book = { name: string }

let book:Book = { name: "Some Name" }
console.log(book.name);


let value:unknown;
value = "Test";
value = 123

// value.toUpperCase(); // this is an error
if (typeof  value === "string") value.toUpperCase();
