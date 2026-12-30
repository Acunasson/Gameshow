// Isolated simulation. No requests, persistent data or player credentials.
window.quizDemo = (() => {
  const questions = window.sampleQuestions;
  const names = ['Du','Max','Liv','Sam','Iris','Noel'];
  const duration = 30;
  let points = names.map(()=>0);
  let round = -1, phase = 'lobby', deadline = 0;
  let choices = names.map(()=>null);

  function play(input) {
    const now = performance.now();
    const left = Math.max(0, (deadline-now)/1000);
    if (phase === 'open') {
      for (let i=1;i<names.length;i++) {
        if (duration-left >= i*1.65 || input.action==='lock') {
          const correct = questions[round][2];
          choices[i] = (round*3+i*7)%10 < 10-i-round*.45 ? correct : (correct+1+(i+round)%3)%4;
        }
      }
      if (!left || input.action==='lock') phase='locked';
    }
    if (input.phase===phase && input.round===round) {
      if (input.action==='vote' && phase==='open') choices[0]=input.choice;
      if (input.action==='advance') {
        if (phase==='locked') {
          points=points.map((score,i)=>score+Number(choices[i]===questions[round][2]));
          phase='result';
        } else if (phase==='final') {
          phase='lobby';
          round=-1;
          points.fill(0);
          choices.fill(null);
        } else if (phase==='lobby'||phase==='result') {
          if (round+1===questions.length) phase='final';
          else {
            round++;
            choices.fill(null);
            deadline=now+duration*1000;
            phase='open';
          }
        }
      }
    }
    const [q,options,correct,reason]=questions[round]||[];
    return {
      admin:true,phase,round,duration,total:questions.length,
      left:Math.max(0,(deadline-now)/1000),choice:choices[0],
      count:choices.filter(c=>c!==null).length,score:points[0],
      board:names.map((name,i)=>[name,points[i]]).sort((a,b)=>b[1]-a[1]),
      q,options,...(phase==='result'?{correct,reason,votes:options.map((_,i)=>choices.filter(c=>c===i).length)}:{})
    };
  }
  return {play};
})();
