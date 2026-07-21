const vectors = {
  A: [-5, 2],
  E: [4, 0],
  B: [2, 0],
  C: [0, 5],
};

function rotate([x, y], quarterTurns) {
  for (let i = 0; i < quarterTurns; i += 1) [x, y] = [-y, x];
  return [x, y];
}

const names = Object.keys(vectors);
for (let a = 0; a < 4; a += 1) {
  for (let e = 0; e < 4; e += 1) {
    for (let b = 0; b < 4; b += 1) {
      for (let c = 0; c < 4; c += 1) {
        const turns = [a, e, b, c];
        const oriented = names.map((name, index) => rotate(vectors[name], turns[index]));
        const sum = oriented.reduce(([sx, sy], [x, y]) => [sx + x, sy + y], [0, 0]);
        if (sum[0] === 0 && sum[1] === 0) {
          process.stdout.write(`${names.map((name, i) => `${name}:${turns[i]}=>${oriented[i]}`).join(' ')}\n`);
        }
      }
    }
  }
}
