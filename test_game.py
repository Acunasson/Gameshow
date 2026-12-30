import unittest
from unittest.mock import patch
import server as game

class Quiz(unittest.TestCase):
    @patch('server.time.monotonic')
    def test_game(self, clock):
        game.url='http://localhost:8080'
        clock.return_value=0
        a,b=[game.play(dict(action='join',name=n))['key'] for n in ('A','B')]
        def act(key, action='advance', **kwargs):
            return game.play(dict(key=key,action=action,phase=game.phase,round=game.index,**kwargs))
        for i,(_,_,correct,_) in enumerate(game.questions):
            self.assertEqual(act(game.host)['phase'],'open')
            self.assertNotIn('correct',act(a))
            self.assertEqual(game.phase,'open')
            act(a,'vote',choice=(correct+1)%4,seq=1)
            act(a,'vote',choice=correct,seq=3)
            self.assertEqual(act(a,'vote',choice=(correct+1)%4,seq=2)['choice'],correct)
            clock.return_value=game.deadline
            self.assertIsNone(act(b,'vote',choice=correct,seq=1)['choice'])
            self.assertEqual(game.phase,'locked')
            self.assertNotIn('correct',act(b))
            self.assertEqual(act(game.host)['correct'],correct)
            self.assertEqual(act(a)['score'],i+1)
        self.assertEqual(act(game.host)['phase'],'final')
        self.assertEqual(act(game.host)['board'],[])

if __name__=='__main__':
    unittest.main()
