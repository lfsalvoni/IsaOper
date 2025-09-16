#!C:\perl\bin\perl.exe
##############################################################################
# Programa Principal
##############################################################################
use strict;
use lib qw(/Servidor/isa/modulos);

use CGI;
use Std::Config;
use Std::Fecha;
use Seg::Mensaje;
use Ope::Config;
use Ope::OpeListado;
use Excel::Writer::XLSX;
use Mail::Sendmail;
use MIME::QuotedPrint;
use MIME::Base64;
use Date::Simple('date','today','ymd');

my $conexionbd = Std::BD->conecto(); 

my $resultado = &ListadoCC();	
my $pantalla= "Archivo Generado! Para verlo haga <a target=_blank href=\"" . $Ope::Config::dirarchivosexcel  . $resultado .  "\">Click Aquí</a>.";


# my $mensaje = Seg::Mensaje->new($conexionbd->conexion());
	    
# $mensaje->settitulo('Listados de Comprobantes');
# $mensaje->setcuerpo($pantalla);
# $mensaje->mostrar();


	
exit 1;

  


sub ListadoCC()
{

	my $file_name = "DeudaClientes" . $$ . ".xlsx";
	
	$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO ' . '<br>');
	
	
	# Creo el Archivo Excel  
	# Create a new workbook and add a worksheet
	my $archivo   = $Ope::Config::dirarchivosexcel  .  $file_name;

	my $workbook  = Excel::Writer::XLSX->new($archivo);
	my $worksheet = $workbook->add_worksheet();

	# Set the column width for columns 1, 2, 3 and 4
	$worksheet->set_column(0, 0, 12); # COD_CLIENT
	$worksheet->set_column(1, 1, 60); # RAZON_SOCI
	$worksheet->set_column(2, 2, 10); # COD_CLASIF
	$worksheet->set_column(3, 3, 25); # DESCRIP
	$worksheet->set_column(4, 4, 12); # ETS
	$worksheet->set_column(5, 5, 8); # DAYS
	$worksheet->set_column(6, 6, 10); # ESTATUS
	$worksheet->set_column(7, 7, 12); # USD
	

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
	$fmt_txtCeleste->set_size(12);
	$fmt_txtCeleste->set_align('left');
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
	my $f_priceCelesteClaro = $workbook->add_format();
	$f_priceCelesteClaro->set_bold();
	$f_priceCelesteClaro->set_size(12);
	$f_priceCelesteClaro->set_align('right');
	##$f_price->set_num_format('0.00');
	$f_priceCelesteClaro->set_num_format('#,##0.00');
	$f_priceCelesteClaro->set_border(2);
	$f_priceCelesteClaro->set_border_color('black');
	$f_priceCelesteClaro->set_bg_color('#DDEBF7');
		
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
		
		
	my $head_line = 3;
		
	$worksheet->write($head_line, 0, 'COD_CLIENT', 		$header);
	$worksheet->write($head_line, 1, 'RAZON SOCIAL', 	$header);
	$worksheet->write($head_line, 2, 'COD_CLASIF', 		$header);
	$worksheet->write($head_line, 3, 'BUQUE', 			$header);
	$worksheet->write($head_line, 4, 'ETS', 			$header);
	$worksheet->write($head_line, 5, 'DAYS',		 	$header);
	$worksheet->write($head_line, 6, 'STATUS', 			$header);
	$worksheet->write($head_line, 7, 'USD', 			$header);
			
				
	my $rec_line = $head_line + 1;	
	
	my $query	= Std::Query->new($conexionbd->conexion());
	my $totgral = 0.00;
	
	my $queryst	 = "";
	$queryst	.=" SELECT g12.COD_CLIENT, SUM(
				IIf(([T_COMP] In ('FAC','N/D','NDI','DFD','RED')),([UNIDADES]),-([UNIDADES])) ) AS IMPORTE_TOTAL_USD 
					FROM isa_2005_solo_informes.dbo.GVA12_VISTA g12	
				WHERE  g12.ESTADO  In ('PEN','CTA')
				GROUP BY g12.COD_CLIENT
				ORDER BY SUM(IIf(([T_COMP] In ('FAC','N/D','NDI','DFD','RED')),([UNIDADES]),-([UNIDADES])) ) DESC  ";
				
	$query->querymultiple($queryst);
	my $arregloclientes	= $query->getfilas();		   
	my $cantclientes	= $query->getcantfilas();		  
	
	for (my $x_cli=0; $x_cli<$cantclientes; $x_cli++)
	{
      
		$queryst = " SELECT g12.COD_CLIENT, g14.RAZON_SOCI, g12.T_COMP, g12.N_COMP, 
					g12.FECHA_EMIS, g12.ESTADO, g12.COD_CLASIF, g81.DESCRIP, 
					CONVERT(varchar, Max(isa_operaciones_puertos.fecha_salida_real), 105) AS ETS, 
					datediff(day, Max(isa_operaciones_puertos.fecha_salida_real), getdate()) AS Days, 
					IIf([fecha_da_sent] Is Not Null,'LIQ','') AS Status, 
					g12.MON_CTE, IIf(([T_COMP] In ('FAC','N/D','NDI','DFD','RED')),([UNIDADES]),-([UNIDADES])) AS IMPORTE_USD, 
					g12.COTIZ, IIf(([T_COMP] In ('FAC','N/D','NDI','DFD','RED')),([IMPORTE]),-([IMPORTE])) AS ARS
					FROM ((isa_2005_solo_informes.dbo.GVA12_VISTA g12 INNER JOIN isa_2005_solo_informes.dbo.GVA14 g14 ON g12.COD_CLIENT = g14.COD_CLIENT 
							AND g14.COD_CLIENT = '" . $arregloclientes->[$x_cli]{'COD_CLIENT'} . "') 
							INNER JOIN isa_2005_solo_informes.dbo.GVA81 g81 ON g12.COD_CLASIF = g81.COD_CLASIF) 
							INNER JOIN (isa_operaciones_cab 
								LEFT JOIN isa_operaciones_puertos 
									ON isa_operaciones_cab.id_operacion = isa_operaciones_puertos.id_operacion) 
									ON g12.COD_CLASIF = isa_operaciones_cab.nro_ext_operacion COLLATE Modern_Spanish_CI_AI
				GROUP BY g12.COD_CLIENT, g14.RAZON_SOCI, g12.T_COMP, g12.N_COMP, 
						g12.FECHA_EMIS, g12.ESTADO, g12.COD_CLASIF, g81.DESCRIP, 
							IIf([fecha_da_sent] Is Not Null,'LIQ',''), 
						 g12.MON_CTE, IIf(([T_COMP] In ('FAC','N/D','NDI','DFD','RED')),([UNIDADES]),-([UNIDADES])), 
						g12.COTIZ, IIf(([T_COMP] In ('FAC','N/D','NDI','DFD','RED')),([IMPORTE]),-([IMPORTE]))
				HAVING ((g12.ESTADO) In ('PEN','CTA'))
				ORDER BY g14.RAZON_SOCI,  g12.COD_CLASIF, 
						Max(isa_operaciones_puertos.fecha_salida_real) desc; ";
		$query->querymultiple($queryst);
		my $arregloclideuda	= $query->getfilas();		   
		my $cantcliedeuda	= $query->getcantfilas();
		$Std::Config::debugging_digikol->ShowOnDebug('En ver...Consulta x cliente ------ <br>' . $queryst . ' <br>---------');
		my $opeant 		= -1;
		my $primerope	= 1;
		my $totope		= 0.00;
		
		

		for (my $x_ops=0; $x_ops<$cantcliedeuda; $x_ops++)
		{
		  	if ( $opeant ne $arregloclideuda->[$x_ops]{'COD_CLASIF'})
			{
				if ( !$primerope )
				{
					$worksheet->write($rec_line, 0, $arregloclideuda->[$x_ops - 1]{'COD_CLIENT'} , 	$f_text);
					$worksheet->write($rec_line, 1, $arregloclideuda->[$x_ops - 1]{'RAZON_SOCI'} , 	$f_text);
					$worksheet->write($rec_line, 2, $arregloclideuda->[$x_ops - 1]{'COD_CLASIF'} , 	$f_text);
					$worksheet->write($rec_line, 3, $arregloclideuda->[$x_ops - 1]{'DESCRIP'} , 	$f_text);
					$worksheet->write($rec_line, 4, $arregloclideuda->[$x_ops - 1]{'ETS'} ,     	$f_date);
					$worksheet->write($rec_line, 5, $arregloclideuda->[$x_ops - 1]{'Days'} , 	  	$f_text);
					$worksheet->write($rec_line, 6,$arregloclideuda->[$x_ops - 1]{'Status'}  , 	  	$f_text);
					$worksheet->write($rec_line, 7, $totope  							,	  	$f_price);
											
					$rec_line 	+= 1;
					$totope  = 0.00;
					
				} else {
					$primerope = 0; 				
				}	
							
				$opeant = $arregloclideuda->[$x_ops]{'COD_CLASIF'};
				
			}
				 
			$totope 	= $totope +  $arregloclideuda->[$x_ops]{'IMPORTE_USD'};
			$Std::Config::debugging_digikol->ShowOnDebug(' ---- ------ OPE  : ' . $opeant .  ' Importe: ' .  
							$arregloclideuda->[$x_ops]{'IMPORTE_USD'} . '<br>---------');
		} ## fin for operaciones
							
		$rec_line 	+= 1;
		$worksheet->write($rec_line, 0, 'TOTAL' 					, 	$fmt_txtCeleste);
		$worksheet->write($rec_line, 1, $arregloclientes->[$x_cli]{'COD_CLIENT'}, 	$fmt_txtCeleste);
		$worksheet->write($rec_line, 2, '' 							, 	$fmt_txtCeleste);
		$worksheet->write($rec_line, 3, '' 							, 	$fmt_txtCeleste);
		$worksheet->write($rec_line, 4, '' 							,   $fmt_txtCeleste);
		$worksheet->write($rec_line, 5, '' 							, 	$fmt_txtCeleste);
		$worksheet->write($rec_line, 6, ''  						, 	$fmt_txtCeleste);
		$worksheet->write($rec_line, 7 , $arregloclientes->[$x_cli]{'IMPORTE_TOTAL_USD'} ,   $f_priceCelesteClaro); 
		
		$totgral = $totgral + $arregloclientes->[$x_cli]{'IMPORTE_TOTAL_USD'};
		$rec_line ++;
			
	} ## Clientes.....
	
	$worksheet->write($rec_line, 0, 'TOTAL GENERAL' ,    	$header); 
	$worksheet->write($rec_line, 1, '' ,    				$header); 
	$worksheet->write($rec_line, 2, '' ,    				$header); 
	$worksheet->write($rec_line, 3, '' ,    				$header); 
	$worksheet->write($rec_line, 4, '' ,    				$header); 
	$worksheet->write($rec_line, 5, '' ,    				$header); 
	$worksheet->write($rec_line, 6 , $totgral ,    	$f_priceCeleste); 
	$worksheet->write($rec_line, 7, '' ,    				$header); 
	$rec_line ++;
	
	$workbook->close();	
	
	#####&mandoMail($archivo, $file_name);
	
	return $file_name;
			
	
}

sub mandoMail(){
	my $p_archivo			= shift;
	my $p_file_name			= shift;
	
	
	
	my %mail = (
         from => 'mquinteros@isa-agents.com.ar',
         to => 'ssperoni@isa-agents.com.ar',
		 ##to => 'mquinteros@isa-agents.com.ar',
		 cc => 'mquinteros@isa-agents.com.ar',
		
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

###$mail{Smtp} = 'isaglobal-ex01.isa-agents.com.ar';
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
