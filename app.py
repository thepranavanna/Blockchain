from flask import Flask, render_template, request, redirect
import hashlib, time, json

app = Flask(__name__)

class Block:
    def __init__(self, index, transactions, timestamp, previous_hash):
        self.index = index
        self.transactions = transactions
        self.timestamp = timestamp
        self.previous_hash = previous_hash
        self.hash = self.calculate_hash()

    def calculate_hash(self):
        block_string = json.dumps({
            "index": self.index,
            "transactions": self.transactions,
            "timestamp": self.timestamp,
            "previous_hash": self.previous_hash
        }, sort_keys=True).encode()

        return hashlib.sha256(block_string).hexdigest()


class Blockchain:
    def __init__(self):
        self.chain = [self.create_genesis_block()]
        self.pending_transactions = []

    def create_genesis_block(self):
        return Block(0, ["Genesis Block"], time.time(), "0")

    def get_latest_block(self):
        return self.chain[-1]

    def add_transaction(self, sender, receiver, amount):
        self.pending_transactions.append(
            {"sender": sender, "receiver": receiver, "amount": amount}
        )

    def mine_block(self):
        if not self.pending_transactions:
            return False
        
        new_block = Block(
            len(self.chain),
            self.pending_transactions,
            time.time(),
            self.get_latest_block().hash
        )

        self.chain.append(new_block)
        self.pending_transactions = []
        return True

blockchain = Blockchain()


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        sender = request.form["sender"]
        receiver = request.form["receiver"]
        amount = request.form["amount"]
        blockchain.add_transaction(sender, receiver, amount)
        return redirect("/")

    return render_template("index.html", chain=blockchain.chain)


@app.route("/mine")
def mine():
    blockchain.mine_block()
    return redirect("/")


if __name__ == "__main__":
    app.run(port=5000, debug=True)
