from pipe import *
import time; t = time.time(); m = src(sys.argv[1], int(sys.argv[2])); print(sys.argv[1:], len(m.V), '%.0fs' % (time.time()-t))
