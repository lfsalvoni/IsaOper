#!C:\Perl\bin\perl.exe
##############################################################################
# Programa Principal
##############################################################################
use strict;

use lib qw(C:/Perl/site/lib);
use lib qw(G:/Servidor/isa/modulos);

use CGI;
use Std::Config;
use Std::Fecha;
use Seg::Mensaje;
use Ope::Config;
use Ope::OpeListado;
use Excel::Writer::XLSX;
use Excel::Writer::XLSX::Workbook;
use Mail::Sendmail;
use MIME::QuotedPrint;
use MIME::Base64;
use Date::Simple('date','today','ymd');

my $conexionbd = Std::BD->conecto(); 

my $resultado = &ListadoCC();	
	
exit 1;

sub ListadoCC()
{


	my $query	= Std::Query->new($conexionbd->conexion());
	$query->ejecuta("use MsTest");
	
	my $queryst = "";
	$queryst.=" SELECT IsNull(dbo.TLMostrarCodigoDescripcion(TIPO_AUXILIAR.COD_TIPO_AUXILIAR, TIPO_AUXILIAR.DESC_TIPO_AUXILIAR), 'SIN TIPO DE AUXILIAR') AS [tipoauxiliar] ,
					IsNull(dbo.TLMostrarCodigoDescripcion(AUXILIAR.COD_AUXILIAR, AUXILIAR.DESC_AUXILIAR), 'SIN AUXILIAR') AS [auxiliar] ,
					CUENTA.DESC_CUENTA AS [Cuenta] ,
					month(ASIENTO_ANALITICO_CN.FECHA_ASIENTO) AS [mes] ,
					Sum(Case When RENGLON_ANALITICO_CN.D_H = 'D' 
							Then AUXILIAR_ANALITICO_CN.IMPORTE_RENGLON Else ( -1) * AUXILIAR_ANALITICO_CN.IMPORTE_RENGLON End) AS [Saldoa] ,
					AUXILIAR.NRO_ORDEN AS [Nroordena] ,
					MONEDA.COD_MONEDA AS [CodMoneda] 
				FROM 
					CUENTA 
					Inner Join RENGLON_ANALITICO_CN On RENGLON_ANALITICO_CN.ID_CUENTA = CUENTA.ID_CUENTA 
					Inner Join ASIENTO_ANALITICO_CN On ASIENTO_ANALITICO_CN.ID_ASIENTO_ANALITICO_CN = RENGLON_ANALITICO_CN.ID_ASIENTO_ANALITICO_CN 
					Inner Join RENGLON_IMPORTE_ANALITICO_CN On RENGLON_ANALITICO_CN.ID_RENGLON_ANALITICO_CN = RENGLON_IMPORTE_ANALITICO_CN.ID_RENGLON_ANALITICO_CN 
					Inner Join MONEDA On MONEDA.ID_MONEDA = RENGLON_IMPORTE_ANALITICO_CN.ID_MONEDA
					 Inner Join AUXILIAR_ANALITICO_CN On AUXILIAR_ANALITICO_CN.ID_RENGLON_IMPORTE_ANALITICO_CN = RENGLON_IMPORTE_ANALITICO_CN.ID_RENGLON_IMPORTE_ANALITICO_CN 
					 Inner Join TIPO_ASIENTO On TIPO_ASIENTO.ID_TIPO_ASIENTO = ASIENTO_ANALITICO_CN.ID_TIPO_ASIENTO 
					 Left Join LOTE_CN_RECIBIDO On ASIENTO_ANALITICO_CN.ID_LOTE_CN_RECIBIDO = LOTE_CN_RECIBIDO.ID_LOTE_CN_RECIBIDO 
					 Left Join MODULO On MODULO.COD_MODULO = LOTE_CN_RECIBIDO.COD_MODULO Left Join SUCURSAL On LOTE_CN_RECIBIDO.ID_SUCURSAL = SUCURSAL.ID_SUCURSAL 
					 Inner Join AUXILIAR On AUXILIAR.ID_AUXILIAR = AUXILIAR_ANALITICO_CN.ID_AUXILIAR 
					 Inner Join TIPO_AUXILIAR On TIPO_AUXILIAR.ID_TIPO_AUXILIAR = AUXILIAR.ID_TIPO_AUXILIAR
				WHERE 1=1 
					AND YEAR(ASIENTO_ANALITICO_CN.FECHA_ASIENTO) = YEAR(GETDATE()) 
					AND MONTH(ASIENTO_ANALITICO_CN.FECHA_ASIENTO) <= MONTH(GETDATE()) - 1 
					-- AND YEAR(ASIENTO_ANALITICO_CN.FECHA_ASIENTO) = 2024 
					-- AND MONTH(ASIENTO_ANALITICO_CN.FECHA_ASIENTO) <= 12 
					AND RENGLON_IMPORTE_ANALITICO_CN.ID_MONEDA = (SELECT ID_MONEDA_ALTERNATIVA_HABITUAL FROM PARAMETRO_GBL)

				GROUP BY 
					IsNull(dbo.TLMostrarCodigoDescripcion(TIPO_AUXILIAR.COD_TIPO_AUXILIAR, TIPO_AUXILIAR.DESC_TIPO_AUXILIAR), 'SIN TIPO DE AUXILIAR') , 
					IsNull(dbo.TLMostrarCodigoDescripcion(AUXILIAR.COD_AUXILIAR, AUXILIAR.DESC_AUXILIAR), 'SIN AUXILIAR') , 
					CUENTA.DESC_CUENTA , 
					month(ASIENTO_ANALITICO_CN.FECHA_ASIENTO) , 
					IsNull(dbo.TLMostrarCodigoDescripcion(MONEDA.COD_MONEDA, MONEDA.TIPO_MONEDA), 'SIN CÓDIGO DE MONEDA') , 
					AUXILIAR.NRO_ORDEN , TIPO_AUXILIAR.COD_TIPO_AUXILIAR , AUXILIAR.COD_AUXILIAR , MONEDA.COD_MONEDA
				ORDER BY 
					[tipoauxiliar],[Nroordena],[Cuenta],[mes] ";
    

	$query->querymultiple($queryst);
	my $arreglogastos	= $query->getfilas();		   
	my $cantgastos		= $query->getcantfilas();
	

	my $file_name = "MSTest_Listado" . $$ . ".xlsx";
	
	$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO ' . '<br>');
	
	
	# Creo el Archivo Excel  
	# Create a new workbook and add a worksheet
	my $archivo   = $Ope::Config::dirarchivosexcel  .  $file_name;

	my $workbook  = Excel::Writer::XLSX->new($archivo);
	my $worksheet = $workbook->add_worksheet();

	# Set the column width for columns 1, 2, 3 and 4
	$worksheet->set_column(0, 0, 30);
	$worksheet->set_column(1, 1, 40);
	$worksheet->set_column(2, 13, 20);

		# Agrego el Encabezado
	    # Create a format for the column headings
	   my $header = $workbook->add_format();
		$header->set_bold();
		$header->set_size(12);
		$header->set_border(2);
		$header->set_align('LEFT');
		$header->set_border_color('black');
		$header->set_color('black');
		$header->set_bg_color('#2F75B5');

		# Create a format for info puerto
		my $fmt_txtCeleste = $workbook->add_format();
		$fmt_txtCeleste->set_bold();
		$fmt_txtCeleste->set_size(10);
		$fmt_txtCeleste->set_align('center');
		$fmt_txtCeleste->set_border(1);
		$fmt_txtCeleste->set_border_color('black');
		$fmt_txtCeleste->set_bg_color('#DDEBF7');

	    # Create a format for the stock price
	    my $f_price_head = $workbook->add_format();
	    $f_price_head->set_bold();
	    $f_price_head->set_size(12);
	    $f_price_head->set_align('right');
	    $f_price_head->set_num_format('#,##0.00');
		$f_price_head->set_border(2);
		$f_price_head->set_border_color('black');
		$f_price_head->set_bg_color('silver');
		
		# Create a format for the stock price
		my $f_priceCeleste = $workbook->add_format();
		$f_priceCeleste->set_bold();
		$f_priceCeleste->set_size(12);
		$f_priceCeleste->set_align('right');
		##$f_price->set_num_format('0.00');
		$f_priceCeleste->set_num_format('#,##0.00');
		$f_priceCeleste->set_border(2);
		$f_priceCeleste->set_border_color('black');
		$f_priceCeleste->set_bg_color('#2F75B5');
		
	    # Create a format for the stock price
	    my $f_text = $workbook->add_format();
	    $f_text->set_size(12);
	    $f_text->set_align('left');
		$f_text->set_border(1);
		$f_text->set_border_color('black');

	    # Create a format for the stock price
	    my $f_price = $workbook->add_format();
	    $f_price->set_size(12);
	    $f_price->set_align('right');
	    $f_price->set_num_format('#,##0.00');
		$f_price->set_border(1);
		$f_price->set_border_color('black');
		
		 my $f_price_bold = $workbook->add_format();
	    $f_price_bold->set_size(12);
		$f_price_bold->set_bold();
	    $f_price_bold->set_align('right');
	    $f_price_bold->set_num_format('#,##0.00');
		$f_price_bold->set_border(1);
		$f_price_bold->set_border_color('black');

	 		
	    # Create a format for the stock volume
	    my $f_date = $workbook->add_format();
	    $f_date->set_size(12);
	    $f_date->set_align('left');
	    $f_date->set_num_format('dd.mm.yyyy');
		$f_date->set_border(1);
		$f_date->set_border_color('black');
		
		###WHERE 
		###				( (ASIENTO_ANALITICO_CN.FECHA_ASIENTO BETWEEN DATEADD(yy, DATEDIFF(yy, 0, GETDATE()), 0) AND DATEADD(yy, DATEDIFF(yy, 0, GETDATE()) , DATEPART(dy,GETDATE())))) 
		
		
		$queryst ="SELECT 
							max (month(ASIENTO_ANALITICO_CN.FECHA_ASIENTO) ) max_mes
					FROM 
						CUENTA Inner Join RENGLON_ANALITICO_CN On RENGLON_ANALITICO_CN.ID_CUENTA = CUENTA.ID_CUENTA 
								Inner Join ASIENTO_ANALITICO_CN On ASIENTO_ANALITICO_CN.ID_ASIENTO_ANALITICO_CN = RENGLON_ANALITICO_CN.ID_ASIENTO_ANALITICO_CN 
								Inner Join RENGLON_IMPORTE_ANALITICO_CN On RENGLON_ANALITICO_CN.ID_RENGLON_ANALITICO_CN = RENGLON_IMPORTE_ANALITICO_CN.ID_RENGLON_ANALITICO_CN 
								Inner Join MONEDA On MONEDA.ID_MONEDA = RENGLON_IMPORTE_ANALITICO_CN.ID_MONEDA 
								Inner Join AUXILIAR_ANALITICO_CN On AUXILIAR_ANALITICO_CN.ID_RENGLON_IMPORTE_ANALITICO_CN = RENGLON_IMPORTE_ANALITICO_CN.ID_RENGLON_IMPORTE_ANALITICO_CN 
								Inner Join TIPO_ASIENTO On TIPO_ASIENTO.ID_TIPO_ASIENTO = ASIENTO_ANALITICO_CN.ID_TIPO_ASIENTO 
									Left Join LOTE_CN_RECIBIDO On ASIENTO_ANALITICO_CN.ID_LOTE_CN_RECIBIDO = LOTE_CN_RECIBIDO.ID_LOTE_CN_RECIBIDO 
									Left Join MODULO On MODULO.COD_MODULO = LOTE_CN_RECIBIDO.COD_MODULO Left Join SUCURSAL On LOTE_CN_RECIBIDO.ID_SUCURSAL = SUCURSAL.ID_SUCURSAL 
									Inner Join AUXILIAR On AUXILIAR.ID_AUXILIAR = AUXILIAR_ANALITICO_CN.ID_AUXILIAR 
									Inner Join TIPO_AUXILIAR On TIPO_AUXILIAR.ID_TIPO_AUXILIAR = AUXILIAR.ID_TIPO_AUXILIAR
					
					WHERE 1=1 
						  AND YEAR(ASIENTO_ANALITICO_CN.FECHA_ASIENTO) = YEAR(GETDATE()) 
						  AND MONTH(ASIENTO_ANALITICO_CN.FECHA_ASIENTO) <= MONTH(GETDATE()) - 1 	
						--  AND YEAR(ASIENTO_ANALITICO_CN.FECHA_ASIENTO) = 2024
						--AND MONTH(ASIENTO_ANALITICO_CN.FECHA_ASIENTO) <= 12	
						AND RENGLON_IMPORTE_ANALITICO_CN.ID_MONEDA = (SELECT ID_MONEDA_ALTERNATIVA_HABITUAL FROM PARAMETRO_GBL) " ;
	    					
		my $mes_rec	= $query->queryrecord($queryst);
		my $cant_meses = $mes_rec->{'max_mes'};
		
		
		my $head_line = 3;
		
	 	$worksheet->write($head_line, 0, 'AUXILIAR', 		$header);
	    $worksheet->write($head_line, 1, 'CUENTA', 			$header);
		for ( my $m=1; $m <= $cant_meses; $m++)
			{  $worksheet->write($head_line, $m+1, &meses($m) , $header); }
		
		$worksheet->write($head_line, $cant_meses + 2, 'TOTAL CUENTA', 	$header);
		
				
	my $rec_line = $head_line + 1;	
   
    $Std::Config::debugging_digikol->ShowOnDebug('En ver...Consulta ------ <br>' . $queryst . ' <br>---------');
	my $ordena 		= -1;
	my $cuentaaux 	= -1;
	my $primercta	= 1;
	my $primeraux	= 1;
	my $col			= 2;
	my $v_mes 		= 1;
	my $totordena	= 0.00;
	my $totcuenta	= 0.00;
	my $totgral 	= 0.00;
	my @arraymes;
	my @arraytotmes;
	
	
	for (my $x_ops=0; $x_ops<$cantgastos; $x_ops++)
	{
      
		if ( $ordena ne  $arreglogastos->[$x_ops]{'Nroordena'} )
		{
			if ( !$primeraux )
			{
				if ( $v_mes < $cant_meses ) 
				{
					$Std::Config::debugging_digikol->ShowOnDebug('en caumbio auxiliar..----- <br>' . $arreglogastos->[$x_ops]{'Cuenta'} . '  mes :  ' . $v_mes . ' <br>---------');
					for ( my $i=$v_mes; $i<= $cant_meses; $i++)
					{ 	$worksheet->write($rec_line,  $col   , '' ,    		$f_price); 
						$col = $col + 1;
					}
				}
				$Std::Config::debugging_digikol->ShowOnDebug('SUBTOTAL .----- <br>' . $totordena . ' <br>---------');
				$worksheet->write($rec_line, $cant_meses + 2, $totcuenta , 	  	$f_price_bold);
				$rec_line += 1;
				$worksheet->write($rec_line, 0, 'SUBTOTAL'  ,    	$header); 
				$worksheet->write($rec_line, 1, '' 			,    	$header); 
				for ( my $i=2; $i< $cant_meses+2; $i++)
				{ 	
						$worksheet->write($rec_line,  $i  , $arraymes[$i-2] ,   	$f_priceCeleste); 
						$arraytotmes[$i-2] = $arraytotmes[$i-2] + $arraymes[$i-2];
						
				}
				$worksheet->write($rec_line, $cant_meses + 2 , $totordena ,    	$f_priceCeleste); 
				$v_mes = $cant_meses + 1;
				$totgral = $totgral + $totordena;
				$totordena = 0.00;
				$totcuenta = 0.00;
				$cuentaaux ="";
				for ( my $i=0; $i<12; $i++)
					{ $arraymes[$i] = 0;} 
				
			}
			$ordena =  $arreglogastos->[$x_ops]{'Nroordena'};
			$primeraux = 0;
			
		}  
		
		if ( $cuentaaux ne $arreglogastos->[$x_ops]{'Cuenta'})
		{
			
			
			if ( !$primercta )
			{
				
				if ( $v_mes < $cant_meses ) 
				{
					$Std::Config::debugging_digikol->ShowOnDebug('en caumbio cuenta..----- <br>' . $arreglogastos->[$x_ops]{'Cuenta'} . '  mes :  ' . $v_mes . ' <br>---------');
					for ( my $i=$v_mes; $i<= $cant_meses; $i++)
					{ 	$worksheet->write($rec_line,  $col   , '' ,    		$f_price); 
						$col = $col + 1;
					}
				}
				if ($totordena)
					{ $worksheet->write($rec_line, $cant_meses + 2, $totcuenta , 	  	$f_price_bold);}
				$rec_line 	+= 1;
				$col 		= 2;
				$v_mes 		= 1;
				$totcuenta  = 0.00;
			}
			$worksheet->write($rec_line, 0, $arreglogastos->[$x_ops]{'auxiliar'}, 	  	$f_text);
			$worksheet->write($rec_line, 1, $arreglogastos->[$x_ops]{'Cuenta'}, 	  	$f_text);
			$cuentaaux = $arreglogastos->[$x_ops]{'Cuenta'};
			$primercta = 0; 				
		}
			 
			
		$totcuenta 	= $totcuenta +  $arreglogastos->[$x_ops]{'Saldoa'};
		$totordena 	= $totordena + $arreglogastos->[$x_ops]{'Saldoa'};

		$Std::Config::debugging_digikol->ShowOnDebug('En ver..----- <br>' . $arreglogastos->[$x_ops]{'Cuenta'} . '  mes :  ' . $v_mes . ' <br>---------');
		$arraymes[ $arreglogastos->[$x_ops]{'mes'} - 1] = $arraymes[ $arreglogastos->[$x_ops]{'mes'} - 1] + $arreglogastos->[$x_ops]{'Saldoa'};
			
		if ( $v_mes < $arreglogastos->[$x_ops]{'mes'} )
		{
					for ( my $i=$v_mes;$i<  $arreglogastos->[$x_ops]{'mes'} ; $i++)
					{ 	
						$worksheet->write($rec_line,  $col   , '' ,    		$f_price); 
						$col = $col + 1;
						$v_mes++;
					}
					
		}	
			
		$worksheet->write($rec_line,  $col    , $arreglogastos->[$x_ops]{'Saldoa'},    		$f_price); 
		$col = $col + 1;
		
		$v_mes ++;
		
		
		
	}
	
	if ( $v_mes <= $cant_meses ) 
	{
		
		for ( my $i=$v_mes; $i<= $cant_meses; $i++)
		{ 	$worksheet->write($rec_line,  $col   , '' ,    		$f_price); 
			$col = $col + 1;
		}
	}
	$worksheet->write($rec_line, $cant_meses + 2, $totcuenta , 	  	$f_price_bold);
	$rec_line += 1;
	$worksheet->write($rec_line, 0, 'SUBTOTAL' ,    	$header); 
	$worksheet->write($rec_line, 1, '' 			,    	$header); 
	for ( my $i=2; $i< $cant_meses+2; $i++)
		{ 	$worksheet->write($rec_line,  $i  , $arraymes[$i-2] ,   	$f_priceCeleste); 
			$arraytotmes[$i-2] = $arraytotmes[$i-2] + $arraymes[$i-2];
		}
	$worksheet->write($rec_line,$cant_meses + 2 , $totordena ,    	$f_priceCeleste); 	
    $totgral = $totgral + $totordena;
    $rec_line ++;
	
	$worksheet->write($rec_line, 0, 'TOTAL GENERAL' ,    	$header); 
	$worksheet->write($rec_line, 1, '' ,    	$header); 
	for ( my $i=2; $i< $cant_meses+2; $i++)
	{ 	$worksheet->write($rec_line,  $i  , $arraytotmes[$i-2] ,   	$f_priceCeleste); 
		}
	$worksheet->write($rec_line,$cant_meses + 2, $totgral ,    	$f_priceCeleste); 
 
	$rec_line ++;
	
	$workbook->close();	
	
	&mandoMail($archivo, $file_name);
	
	return $file_name;
			
	
}

sub mandoMail(){
	my $p_archivo			= shift;
	my $p_file_name			= shift;
	
	
	 
	my %mail = (
         from => 'mquinteros@isa-agents.com.ar',
		 to => 'ire@ire-prop.com.ar',
		 ##to => 'desarrolloisa@isa-agents.com.ar',
		 cc => 'desarrolloisa@isa-agents.com.ar',
		
		 subject => 'MSTEST -- Reporte  ' .  today() ,
    );


	my $boundary = "====" . time() . "====";
	$mail{'content-type'} = "multipart/mixed; boundary=\"$boundary\"";

					
	my $file = $p_archivo;
	$Std::Config::debugging_digikol->ShowOnDebug('FILE: ' . $file . '<br>');
	open (F, $file) or die "Cannot read $file: $!";
	binmode F; undef $/;
	$mail{body} = encode_base64(<F>);
	close F;

	$boundary = '--'.$boundary;
$mail{body} = <<END_OF_BODY;
$boundary
Content-Type: text/plain; charset="iso-8859-1"
Content-Transfer-Encoding: quoted-printable
$boundary
Content-Type: application/vnd.ms-excel; name="p_file_name"
Content-Disposition: attachment; filename="$p_file_name"
Content-Transfer-Encoding: base64

$mail{body};
$boundary--
END_OF_BODY

####$mail{Smtp} = 'isaglobal-ex01.isa-agents.com.ar';
$mail{Smtp} = '10.32.2.4';

sendmail(%mail) || print "Error: $Mail::Sendmail::error\n";

} 

sub meses {

	my $mes = shift;
	
	$Std::Config::debugging_digikol->ShowOnDebug('Mes en Meses --- > : '  .$mes . '<br>');
	
	
	
	if ($mes == 1 ) {
		return 'ENERO';
	} elsif ( $mes == 2 ) {
		return 'FEBRERO';
	} elsif ( $mes == 3 ) {
		return 'MARZO';
	} elsif ( $mes == 4 ) {
		return 'ABRIL';
	} elsif ( $mes == 5 ) {
		return 'MAYO';
	} elsif ( $mes == 6 ) {
		return 'JUNIO';
	} elsif ( $mes == 7 ) {
		return 'JULIO';
	} elsif ( $mes == 8 ) {
		return 'AGOSTO';
	} elsif ( $mes == 9 ) {
		return 'SEPTIEMBRE';
	} elsif ( $mes == 10 ) {
		return 'OCTUBRE';
	} elsif ( $mes == 11 ) {
		return 'NOVIEMBRE';
	} elsif ( $mes == 12 ) {
		return 'DICIEMBRE';
	}
	
}


1;
