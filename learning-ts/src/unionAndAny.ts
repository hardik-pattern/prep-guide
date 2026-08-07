let test = "Some Test";
let someTest: string = "Some Test";
let number : string | number = "Test";
number = 100;

let status : 'pending' | 'success' | 'error' = 'error';
status = 'pending';

const orders = [1, 2, 3, 4, 5];

orders.forEach(element => {
    console.log(element);
});