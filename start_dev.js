import { spawn } from 'child_process';
import readline from 'readline';

let serverProcess = null;

// Windows-Erkennung
const npmCmd = process.platform === 'win32' ? 'npm.cmd' : 'npm';

function startServer() {
  console.log('\n========================================');
  console.log('🚀 MANAGER (ESM Mode)');
  console.log('   r + Enter -> NEUSTART');
  console.log('   q + Enter -> ENDE');
  console.log('========================================\n');

  // Server starten
  serverProcess = spawn(npmCmd, ['run', 'dev', '--', '--host'], {
    stdio: 'inherit', // Zeigt Server-Logs direkt an
    shell: true
  });
}

function killServer() {
  if (serverProcess) {
    if (process.platform === 'win32') {
      // Windows Kill-Befehl
      spawn('taskkill', ['/pid', serverProcess.pid, '/f', '/t']);
    } else {
      serverProcess.kill();
    }
    serverProcess = null;
  }
}

// Eingabe lesen
const rl = readline.createInterface({
  input: process.stdin,
  output: process.stdout,
  terminal: false
});

startServer();

rl.on('line', (line) => {
  const input = line.trim().toLowerCase();
  
  if (input === 'r') {
    console.log('\n🔄 Starte neu...');
    killServer();
    setTimeout(startServer, 1000); // 1 Sekunde warten
  } 
  else if (input === 'q') {
    console.log('\n👋 Ende.');
    killServer();
    process.exit(0);
  }
});